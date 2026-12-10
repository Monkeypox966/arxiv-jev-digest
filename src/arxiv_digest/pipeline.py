from __future__ import annotations

import json
import logging
import uuid
from collections.abc import Callable, Iterable
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

import httpx

from .arxiv import AnnouncementNotReady, category_matches, fetch_papers
from .clients import (
    DeepSeekClient,
    JevClient,
    decision_key,
    fingerprint,
    profile_key,
    summary_key,
)
from .config import Config, recipients, validate_credentials
from .enrichment import Enricher
from .http import ServiceError
from .institution_assessment import InstitutionAssessor, is_generic_subunit_fragment
from .mailer import SMTPMailer, build_message, send_prepared
from .models import Decision, Paper, Pick, Summary
from .ranking import (
    manual_matches,
    passes_institution_filter,
    rank_paper,
    strip_affiliation_noise,
)
from .report import write_report
from .store import Store, recipient_key
from .usage import UsageTracker

LOG = logging.getLogger(__name__)


def bounded_map(fn: Callable, values: Iterable, workers: int):
    """At most `workers` requests in flight, including when a fatal error occurs."""
    iterator = iter(values)
    executor = ThreadPoolExecutor(max_workers=workers)
    pending = {}

    def submit_next():
        try:
            value = next(iterator)
        except StopIteration:
            return
        pending[executor.submit(fn, value)] = value

    try:
        for _ in range(workers):
            submit_next()
        while pending:
            done, _ = wait(pending, return_when=FIRST_COMPLETED)
            completed = []
            error = None
            for future in done:
                value = pending.pop(future)
                try:
                    completed.append((value, future.result()))
                except Exception as exc:
                    if error is None or getattr(exc, "fatal", False):
                        error = exc
            # Persist completed results before scheduling more paid calls.
            yield from completed
            if error:
                in_flight = {}
                for future, value in list(pending.items()):
                    if not future.cancel():
                        in_flight[future] = value
                pending.clear()
                if in_flight:
                    finished, _ = wait(in_flight)
                    for future in finished:
                        value = in_flight[future]
                        try:
                            yield (value, future.result())
                        except Exception:
                            pass
                raise error
            for _ in completed:
                submit_next()
    finally:
        executor.shutdown(wait=True, cancel_futures=True)


def run(
    config: Config,
    client: httpx.Client,
    *,
    dry_run: bool = False,
    mailer_factory=SMTPMailer,
    now: datetime | None = None,
    outbox_hook: Callable[[], None] | None = None,
    daily_after: time | None = None,
) -> dict:
    now = (now or datetime.now(ZoneInfo(config.timezone))).astimezone(ZoneInfo(config.timezone))
    run_dir = config.output_dir / (now.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:8])
    run_dir.mkdir(parents=True, exist_ok=True)
    usage = UsageTracker(config.budget)
    health = {"schema_version": 1, "started_at": now.isoformat(), "status": "running"}
    try:
        if dry_run and daily_after is not None:
            raise ValueError("Daily delivery guard cannot be used with a dry run")
        result = _run(
            config,
            client,
            dry_run=dry_run,
            mailer_factory=mailer_factory,
            now=now,
            run_dir=run_dir,
            usage=usage,
            outbox_hook=outbox_hook,
            daily_after=daily_after,
        )
        health.update(status="success", stats=result)
        health["warnings"] = [
            label
            for key, label in (
                ("metadata_missing", "部分候选尚未提取到有来源的署名机构，报告已标注。"),
                ("metadata_partial", "部分机构清单尚未完成 PDF 核查，未发送候选可有限补查。"),
                ("institution_deferred", "部分机构达到本轮评估额度，未发送候选已安排补评。"),
                ("metadata_unavailable", "部分元数据来源暂不可用，不等同于论文没有机构或项目。"),
            )
            if result.get(key)
        ]
        return result
    except BaseException as exc:
        health.update(
            status="cancelled" if isinstance(exc, KeyboardInterrupt) else "failed",
            error_type=type(exc).__name__,
            error=str(exc) if isinstance(exc, ServiceError) else type(exc).__name__,
            recovery_required=bool(getattr(exc, "recovery_required", False)),
        )
        raise
    finally:
        health["finished_at"] = datetime.now(ZoneInfo(config.timezone)).isoformat()
        health["usage"] = usage.snapshot()
        for name, data in (("health.json", health), ("usage.json", usage.snapshot())):
            (run_dir / name).write_text(json.dumps(data, ensure_ascii=False, indent=2), "utf-8")


def _run(
    config: Config,
    client: httpx.Client,
    *,
    dry_run: bool,
    mailer_factory,
    now: datetime,
    run_dir,
    usage: UsageTracker,
    outbox_hook: Callable[[], None] | None = None,
    daily_after: time | None = None,
) -> dict:
    addresses = recipients(config)
    # A dry run without configured recipients uses a synthetic preview identity.
    targets = addresses or ["preview@example.invalid"]
    profile = profile_key(config)
    daily_stats = {}
    minimum_announcement = (
        now.date().isoformat() if daily_after is not None and config.arxiv.source == "new" else None
    )
    if daily_after is not None:
        if not addresses:
            raise ValueError("Daily delivery guard requires configured recipients")
        due = datetime.combine(now.date(), daily_after, tzinfo=now.tzinfo)
        daily_stats = {
            "daily_delivery": True,
            "scheduled_for": due.isoformat(),
            "start_delay_seconds": max(0, int((now - due).total_seconds())),
            "skipped_recipients": 0,
        }
        if now < due:
            LOG.info("Daily delivery is not due until %s", due.isoformat())
            return {
                **daily_stats,
                "skip_reason": "before_daily_send_time",
                "emails_sent": 0,
                "selected_unique": 0,
                "usage": usage.snapshot(),
            }
    with Store(config.state_dir) as store:
        store.prune(config.retention.cache_days, now=now)
        if not dry_run:
            for address in targets:
                store.discard_prepared(recipient_key(address))
                pending = store.pending(recipient_key(address))
                if pending:
                    raise ServiceError(
                        f"Unresolved email attempt {pending[0]['id']}; "
                        "check inbox, then use `pending` and `resolve`"
                    )
        if daily_after is not None:
            targets = [
                address
                for address in targets
                if not store.delivered_today(
                    recipient_key(address), now=now, minimum_announcement=minimum_announcement
                )
            ]
            daily_stats["skipped_recipients"] = len(addresses) - len(targets)
            if not targets:
                LOG.info("Daily digest already delivered to all recipients; no APIs or SMTP used")
                return {
                    **daily_stats,
                    "skip_reason": "already_delivered_today",
                    "emails_sent": 0,
                    "selected_unique": 0,
                    "usage": usage.snapshot(),
                }
        validate_credentials(config, send=not dry_run)
        catch_up = config.arxiv.source == "latest" and config.arxiv.catch_up
        source_keys = (
            {
                category: fingerprint(
                    {
                        "categories": [category],
                        "cross_lists": config.arxiv.include_cross_lists,
                        "mode": "latest",
                    }
                )
                for category in config.arxiv.categories
            }
            if catch_up
            else {}
        )
        checkpoints = {
            (address, category): store.checkpoint(recipient_key(address), source_key)
            for address in targets
            for category, source_key in source_keys.items()
        }
        groups = {}
        if catch_up:
            for category in config.arxiv.categories:
                dates = [
                    checkpoints[address, category]
                    for address in targets
                    if checkpoints[address, category]
                ]
                settings = config.arxiv.model_copy(update={"categories": [category]})
                groups[category] = (
                    fetch_papers(settings, client, now=now, since=min(dates))
                    if dates
                    else fetch_papers(settings, client, now=now)
                )
        else:
            try:
                groups[""] = fetch_papers(
                    config.arxiv,
                    client,
                    now=now,
                    **(
                        {"announcement_not_before": minimum_announcement}
                        if minimum_announcement
                        else {}
                    ),
                )
            except AnnouncementNotReady as exc:
                LOG.info("Waiting for arXiv batch %s; observed %s", exc.required, exc.observed)
                return {
                    **daily_stats,
                    "skip_reason": "waiting_for_arxiv_update",
                    "required_announcement_date": exc.required,
                    "announcement_dates": sorted(set(exc.observed.values())),
                    "emails_sent": 0,
                    "selected_unique": 0,
                    "usage": usage.snapshot(),
                }
        announcement_dates = sorted(
            {
                day
                for group in groups.values()
                for day in list(getattr(group, "announcement_dates", []))
                + [p.announced for p in group if p.announced]
            }
        )
        latest_by_group = {
            category: max((p.announced for p in group if p.announced), default="")
            for category, group in groups.items()
        }
        updates = [
            (source_keys[category], date)
            for category, date in latest_by_group.items()
            if category in source_keys and date
        ]
        papers = {}
        for group in groups.values():
            for paper in group:
                if paper.id not in papers or paper.announced > papers[paper.id].announced:
                    papers[paper.id] = paper
        fetched = list(papers.values())
        LOG.info("Fetched %d unique arXiv candidate papers", len(fetched))
        pools, retried, assessment_retried, cooldown_skipped = {}, set(), set(), set()
        cooldown_days = config.selection.version_cooldown_days
        for address in targets:
            pool = {}
            rec_key = recipient_key(address)
            for category, group in groups.items():
                checkpoint = checkpoints.get((address, category))
                for paper in group:
                    in_window = (
                        not catch_up
                        or not paper.announced
                        or paper.announced == latest_by_group[category]
                        or (checkpoint and paper.announced > checkpoint)
                    )
                    if not in_window:
                        continue
                    if store.in_version_cooldown(
                        rec_key, paper.tracking_id, cooldown_days=cooldown_days, now=now
                    ):
                        cooldown_skipped.add(paper.tracking_id)
                        continue
                    if store.eligible(
                        rec_key,
                        profile,
                        paper.tracking_id,
                        now=now,
                        version_cooldown_days=cooldown_days,
                    ):
                        pool[paper.id] = papers[paper.id]
            if config.enrichment.enabled and config.enrichment.retry_missing_affiliations:
                for raw in store.due_metadata(
                    rec_key,
                    profile,
                    now=now,
                    limit=config.enrichment.retry_limit_per_run,
                    version_cooldown_days=cooldown_days,
                ):
                    paper = papers.get(raw["id"]) or Paper(**raw)
                    categories = (
                        paper.categories
                        if config.arxiv.include_cross_lists
                        else paper.categories[:1]
                    )
                    if not any(
                        category_matches(category, allowed)
                        for category in categories
                        for allowed in config.arxiv.categories
                    ):
                        continue
                    pool[paper.id] = paper
                    papers[paper.id] = paper
                    retried.add(paper.id)
            if config.ranking.enabled and config.ranking.assess_unlisted:
                for raw in store.due_assessments(
                    rec_key,
                    profile,
                    now=now,
                    limit=config.ranking.assessment_retry_limit_per_run,
                    version_cooldown_days=cooldown_days,
                ):
                    paper = papers.get(raw["id"]) or Paper(**raw)
                    categories = (
                        paper.categories
                        if config.arxiv.include_cross_lists
                        else paper.categories[:1]
                    )
                    if not any(
                        category_matches(category, allowed)
                        for category in categories
                        for allowed in config.arxiv.categories
                    ):
                        continue
                    pool[paper.id] = paper
                    papers[paper.id] = paper
                    assessment_retried.add(paper.id)
            pools[address] = list(pool.values())
        if cooldown_skipped:
            LOG.info(
                "Skipped %d recent replacement version(s) within %d-day cooldown",
                len(cooldown_skipped),
                cooldown_days,
            )
        wanted = {p.id: p for pool in pools.values() for p in pool}
        decisions = {}
        uncached = []
        for paper in wanted.values():
            cached = store.cached("decision", decision_key(config, paper))
            if cached:
                decisions[paper.id] = Decision.model_validate(cached)
            else:
                uncached.append(paper)
        LOG.info("Screening %d papers with Jev (%d cached)", len(uncached), len(decisions))
        jev = JevClient(config, client, usage=usage)
        for completed, (paper, decision) in enumerate(
            bounded_map(jev.judge, uncached, config.jev.concurrency), 1
        ):
            decisions[paper.id] = decision
            store.cache("decision", decision_key(config, paper), decision.model_dump(), now=now)
            if completed % 100 == 0 or completed == len(uncached):
                LOG.info("Jev screening progress: %d/%d", completed, len(uncached))
        qualified = {
            address: [
                p
                for p in pool
                if not decisions[p.id].excluded
                and decisions[p.id].score >= config.selection.min_score
            ]
            for address, pool in pools.items()
        }
        qualified_papers = {p.id: p for group in qualified.values() for p in group}
        deepseek = DeepSeekClient(config, client, usage=usage)
        details = {}
        detail_calls = 0

        def enrich_papers(group):
            nonlocal detail_calls
            if not config.enrichment.enabled or not group:
                return
            enricher = Enricher(config, client, deepseek)
            uncached_papers = []
            for paper in group.values():
                cached = enricher.cached_details(store, paper, now=now)
                if cached is not None:
                    details[paper.id] = cached
                else:
                    uncached_papers.append(paper)
            completed_count = len(group) - len(uncached_papers)
            if uncached_papers:
                for paper, detail in bounded_map(
                    enricher.enrich, uncached_papers, config.enrichment.concurrency
                ):
                    details[paper.id] = detail
                    detail_calls += 1
                    # Cache temporary failures briefly too; they must not cause
                    # repeated paid extraction within the same retry interval.
                    store.cache("details", enricher.key(paper), detail.model_dump(), now=now)
                    completed_count += 1
                    if completed_count % 5 == 0 or completed_count == len(group):
                        LOG.info(
                            "Affiliation metadata progress: %d/%d", completed_count, len(group)
                        )
            elif group:
                LOG.info("Affiliation metadata progress: %d/%d (cached)", len(group), len(group))

        rankings = {}
        institution_assessments = {}
        institution_lookups = 0
        if config.ranking.enabled:
            # Every relevant candidate gets the same opportunity for affiliation
            # verification. Enriching only the old Top K would bias selection.
            enrich_papers(qualified_papers)
            if config.ranking.assess_unlisted:
                assessor = InstitutionAssessor(config, client, deepseek, store, now=now)
                for paper_id in sorted(details, key=lambda id: (id not in assessment_retried, id)):
                    detail = details[paper_id]
                    verified = detail.verified_affiliations()
                    best_manual = max(
                        (
                            match.score
                            for affiliation in verified
                            for match in manual_matches(affiliation.institution, config.ranking)
                        ),
                        default=0.0,
                    )
                    if best_manual >= 1.0:
                        # A paper with a manual S-tier institution is already at the ceiling;
                        # assessing remaining co-affiliations cannot change its score.
                        continue
                    for affiliation in verified:
                        name = affiliation.institution
                        key = strip_affiliation_noise(name)
                        if (
                            key not in institution_assessments
                            and not manual_matches(name, config.ranking)
                            and not is_generic_subunit_fragment(name)
                        ):
                            institution_assessments[key] = assessor.assess(name)
                institution_lookups = assessor.lookups
                store.export_institutions()
            rankings = {
                p.id: rank_paper(
                    p,
                    decisions[p.id].score,
                    details.get(p.id),
                    config.ranking,
                    assessments=institution_assessments,
                )
                for p in qualified_papers.values()
            }
        selected = {}
        for address, pool in qualified.items():
            ranked = sorted(
                (
                    p
                    for p in pool
                    if not config.ranking.enabled
                    or passes_institution_filter(rankings[p.id], config.ranking)
                ),
                key=lambda p: (
                    -(rankings[p.id].score if rankings else decisions[p.id].score),
                    -decisions[p.id].score,
                    p.id,
                ),
            )
            selected[address] = ranked[: config.selection.top_k]
        summary_papers = {p.id: p for group in selected.values() for p in group}
        if config.ranking.enabled:
            run_dir.mkdir(parents=True, exist_ok=True)
            audit = {
                "institution_weight": config.ranking.institution_weight,
                "min_institution_score": config.ranking.min_institution_score,
                "high_relevance_bypass": config.ranking.high_relevance_bypass,
                "neutral_score": config.ranking.neutral_score,
                "unknown_policy": config.ranking.unknown_policy,
                "unlisted_policy": config.ranking.unlisted_policy,
                "papers": [
                    {
                        "id": p.id,
                        "title": p.title,
                        "url": p.url,
                        "details": details[p.id].model_dump() if p.id in details else None,
                        "ranking": rankings[p.id].model_dump(),
                        "passes_institution_filter": passes_institution_filter(
                            rankings[p.id], config.ranking
                        ),
                        "selected_for_any_recipient": p.id in summary_papers,
                    }
                    for p in qualified_papers.values()
                ],
            }
            (run_dir / "ranking-audit.json").write_text(
                json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        else:
            enrich_papers(summary_papers)
        summaries = {}
        unsummarized = []
        for paper in summary_papers.values():
            cached = store.cached("summary", summary_key(config, paper))
            if cached:
                summaries[paper.id] = Summary.model_validate(cached)
            else:
                unsummarized.append(paper)
        LOG.info("Summarizing %d selected papers (%d cached)", len(unsummarized), len(summaries))
        for completed, (paper, summary) in enumerate(
            bounded_map(deepseek.summarize, unsummarized, config.deepseek.concurrency), 1
        ):
            summaries[paper.id] = summary
            store.cache("summary", summary_key(config, paper), summary.model_dump(), now=now)
            if completed % 5 == 0 or completed == len(unsummarized):
                LOG.info("DeepSeek summary progress: %d/%d", completed, len(unsummarized))
        stats = {
            **daily_stats,
            "fetched": len(fetched),
            "fetched_by_type": {
                kind: sum(p.announcement_type == kind for p in fetched)
                for kind in ("new", "cross", "replace")
            },
            "metadata_retries": len(retried),
            "institution_assessment_retries": len(assessment_retried),
            "version_cooldown_skipped": len(cooldown_skipped),
            "new_candidates": len(wanted),
            "jev_calls": len(uncached),
            "summary_calls": len(unsummarized),
            "relevance_qualified": len(qualified_papers),
            "metadata_lookups": detail_calls,
            "institution_assessment_lookups": institution_lookups,
            "institution_deferred": sum(item.deferred for item in institution_assessments.values()),
            "institution_filtered": sum(
                not passes_institution_filter(r, config.ranking) for r in rankings.values()
            ),
            "institution_unknown": sum(r.status == "unknown" for r in rankings.values()),
            "institution_unlisted": sum(r.status == "unlisted" for r in rankings.values()),
            "metadata_missing": sum(not d.verified_affiliations() for d in details.values()),
            "metadata_partial": sum(d.affiliation_status == "partial" for d in details.values()),
            "metadata_unavailable": sum(bool(d.failed_sources) for d in details.values()),
            "selected_unique": len(summary_papers),
            "selected_by_type": {
                kind: sum(p.announcement_type == kind for p in summary_papers.values())
                for kind in ("new", "cross", "replace")
            },
            "emails_sent": 0,
            "dry_run": dry_run,
            "announcement_dates": announcement_dates,
            "usage": usage.snapshot(),
        }
        usage.assert_within_limits()
        for index, address in enumerate(targets, 1):
            picks = [
                Pick(p, decisions[p.id], summaries[p.id], details.get(p.id), rankings.get(p.id))
                for p in selected[address]
            ]
            directory = run_dir if len(targets) == 1 else run_dir / f"digest-{index}"
            subject, text, html = write_report(
                directory,
                config,
                picks,
                now,
                {k: v for k, v in stats.items() if k != "emails_sent"},
            )
            LOG.info("Saved %d-paper report to %s", len(picks), directory)
            if dry_run:
                continue
            key = recipient_key(address)
            if config.ranking.enabled and config.ranking.assess_unlisted:
                chosen = {p.id for p in selected[address]}
                qualified_ids = {p.id for p in qualified[address]}
                for paper in pools[address]:
                    ranking = rankings.get(paper.id)
                    incomplete = (
                        [item for item in ranking.assessments if item.status == "neutral"]
                        if ranking
                        else []
                    )
                    if (
                        paper.id in qualified_ids
                        and paper.id not in chosen
                        and ranking.institution_score < 1
                        and incomplete
                    ):
                        deadlines = []
                        for item in incomplete:
                            try:
                                assessed = datetime.fromisoformat(item.assessed_on)
                                if assessed.tzinfo is None:
                                    assessed = now
                            except ValueError:
                                assessed = now
                            hours = 24 if item.deferred else config.ranking.assessment_retry_hours
                            deadlines.append(assessed + timedelta(hours=hours))
                        store.queue_assessment_retry(
                            key,
                            profile,
                            paper.to_dict(),
                            now=now,
                            retry_at=max(now + timedelta(hours=1), min(deadlines)),
                        )
                    elif paper.id not in chosen:
                        store.clear_assessment_retry(key, profile, paper.tracking_id)
            if config.enrichment.enabled and config.enrichment.retry_missing_affiliations:
                chosen = {p.id for p in selected[address]}
                for paper in qualified[address]:
                    detail = details.get(paper.id)
                    if detail and (
                        not detail.verified_affiliations() or detail.affiliation_status == "partial"
                    ):
                        if paper.id not in chosen:
                            store.queue_metadata_retry(
                                key,
                                profile,
                                paper.to_dict(),
                                now=now,
                                delay_hours=config.enrichment.incomplete_cache_hours,
                                max_attempts=config.enrichment.retry_attempts,
                            )
                    elif detail is not None and paper.id not in chosen:
                        store.clear_metadata_retry(key, None, paper.tracking_id)
            candidates = [p.tracking_id for p in pools[address]]
            if not picks:
                store.mark_reviewed(key, profile, candidates, checkpoint_updates=updates)
                LOG.info("No new matches for recipient %d; email skipped", index)
                continue
            # Authenticate before preparing an outbox entry: a failed login cannot send mail.
            with mailer_factory(config) as mailer:
                usage.assert_within_limits()
                delivery = store.prepare(
                    key,
                    profile,
                    candidates,
                    [p.paper.id for p in picks],
                    announcement=min(announcement_dates, default=""),
                    checkpoint_updates=updates,
                    staged=True,
                    selected_versions=[
                        (p.paper.id, p.paper.versioned_id.removeprefix(p.paper.id))
                        for p in picks
                        if p.paper.version
                    ],
                )
                try:
                    message = build_message(config, address, delivery, subject, text, html, now)
                except BaseException:
                    store.cancel_before_send(delivery)
                    raise
                send_prepared(store, delivery, mailer, message, outbox_hook=outbox_hook, now=now)
                stats["emails_sent"] += 1
                LOG.info("Delivered digest to recipient %d", index)
        if not dry_run and not stats["emails_sent"]:
            stats["skip_reason"] = "no_matching_papers"
        LOG.info(
            "Completed: %d unique selections; %d emails sent",
            stats["selected_unique"],
            stats["emails_sent"],
        )
        return {**stats, "output_dir": str(run_dir)}
