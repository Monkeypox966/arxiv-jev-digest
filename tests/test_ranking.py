import json
from datetime import UTC, datetime
from pathlib import Path

import httpx
import pytest
from conftest import atom, jev_response
from pydantic import ValidationError

from arxiv_digest.clients import decision_key, fingerprint, profile_key, summary_key
from arxiv_digest.config import Config, RankingSettings
from arxiv_digest.models import Affiliation, Decision, PaperDetails, Pick
from arxiv_digest.pipeline import run
from arxiv_digest.ranking import matches_alias, passes_institution_filter, rank_paper
from arxiv_digest.report import render, write_report


def details(paper, *institutions):
    return PaperDetails(
        affiliations=[
            Affiliation(institution=name, authors=paper.authors) for name in institutions
        ],
        sources=[paper.pdf_url],
    )


@pytest.mark.parametrize(
    ("institution", "alias", "expected"),
    [
        ("MIT CSAIL", "MIT", True),
        ("MITRE Corporation", "MIT", False),
        ("Smith Lab", "MIT", False),
        ("University of Washington", "Washington University", False),
        ("清华大学自动化系", "清华大学", True),
        ("ETH Zürich", "ETH Zürich", True),
        ("ＮＶＩＤＩＡ Research", "NVIDIA", True),
    ],
)
def test_affiliation_alias_boundaries_and_unicode(institution, alias, expected):
    assert matches_alias(institution, alias) is expected


def test_highest_institution_score_not_number_of_authors_or_affiliations(paper):
    settings = RankingSettings(enabled=True)
    single = rank_paper(paper, 0.9, details(paper, "MIT"), settings)
    multiple = rank_paper(paper, 0.9, details(paper, "MIT", "NVIDIA", "Stanford"), settings)
    assert single.score == multiple.score == pytest.approx(0.92)
    assert single.institution_score == multiple.institution_score == 1
    assert len(multiple.matches) == 3


def test_does_not_confuse_physical_intelligence_lab_with_pi_company(paper):
    settings = RankingSettings(enabled=True)
    lab = rank_paper(
        paper, 0.9, details(paper, "Physical Intelligence Lab, Tongji University"), settings
    )
    company = rank_paper(paper, 0.9, details(paper, "Physical Intelligence"), settings)
    assert lab.institution_score == 0.8
    assert [m.rule for m in lab.matches] == ["Tongji University"]
    assert company.institution_score == 1


@pytest.mark.parametrize("missing", ["sources", "affiliations"])
def test_missing_evidence_is_unknown_and_not_guessed(paper, missing):
    value = details(paper, "MIT")
    if missing == "sources":
        value.sources = []
    else:
        value.affiliations = []
    settings = RankingSettings(enabled=True)
    result = rank_paper(paper, 0.95, value, settings)
    assert result.status == "unknown"
    assert result.institution_score == settings.neutral_score
    assert passes_institution_filter(result, settings)
    settings.unknown_policy = "exclude"
    assert not passes_institution_filter(result, settings)


def test_verified_unlisted_and_lower_scores_are_filtered(paper):
    settings = RankingSettings(enabled=True)
    unlisted = rank_paper(paper, 0.99, details(paper, "Unlisted University"), settings)
    assert unlisted.status == "unlisted"
    assert passes_institution_filter(unlisted, settings)
    settings.unlisted_policy = "exclude"
    assert not passes_institution_filter(unlisted, settings)
    lower = rank_paper(paper, 0.99, details(paper, "ROBOTIS"), settings)
    assert passes_institution_filter(lower, settings)
    settings.min_institution_score = 0.8
    assert not passes_institution_filter(lower, settings)


@pytest.mark.parametrize(
    "mutation",
    [
        lambda c: c["ranking"].update(enabled=True),  # enrichment is disabled
        lambda c: c["ranking"].update(institution_weight=0.51),
        lambda c: c["ranking"].update(min_institution_score=float("nan")),
        lambda c: c["ranking"].update(unknown_policy="guess"),
        lambda c: c["ranking"].update(institutions=[{"name": "X", "score": 1, "aliases": [" "]}]),
    ],
)
def test_invalid_ranking_configuration(config, mutation):
    data = config.model_dump()
    mutation(data)
    with pytest.raises(ValidationError):
        Config.model_validate(data)


def test_ranking_changes_review_profile_but_preserves_existing_model_caches(config, paper):
    old_profile, old_decision, old_summary = (
        profile_key(config),
        decision_key(config, paper),
        summary_key(config, paper),
    )
    # Exact legacy cache key compatibility, including its nested fingerprint.
    assert old_decision == fingerprint(
        [old_profile, paper.id, paper.title, paper.abstract, paper.categories]
    )
    config.ranking.enabled = True
    assert profile_key(config) != old_profile
    assert decision_key(config, paper) == old_decision
    assert summary_key(config, paper) == old_summary
    profile = profile_key(config)
    config.ranking.min_institution_score = 0.8
    assert profile_key(config) != profile
    assert decision_key(config, paper) == old_decision


def test_report_keeps_ranking_evidence_in_json_instead_of_email(config, paper, summary):
    config.ranking.enabled = True
    value = details(paper, "MIT <script>")
    ranking = rank_paper(paper, 0.9, value, config.ranking)
    pick = Pick(
        paper,
        Decision(score=0.9, interests={}, exclusions={}, excluded=False, model="test"),
        summary,
        value,
        ranking,
    )
    _, text, html = render(config, [pick], datetime.now(UTC), {})
    assert "机构：Massachusetts Institute of Technology" in text
    assert "综合排序分" not in text + html
    assert "机构偏好分" not in text + html
    assert "MIT <script> →" not in text + html
    assert "<script>" not in html
    assert pick.to_dict()["ranking"]["matches"][0]["alias"] == "MIT"
    assert pick.to_dict()["details"]["affiliations"][0]["institution"] == "MIT <script>"


def test_brief_email_collapses_departments_and_keeps_full_records(config, paper, summary):
    from dataclasses import replace

    paper = replace(paper, authors=["A. Author", "B. Author", "C. Author", "D. Author"])
    value = details(paper, "MIT CSAIL", "MIT EECS", "Stanford", "NVIDIA")
    value.notes = ["PDF 作者机构包已按明确数字标号核对。"]
    value.project_url = "https://project.example/"
    ranking = rank_paper(paper, 0.9, value, config.ranking)
    pick = Pick(
        paper,
        Decision(score=0.9, interests={}, exclusions={}, excluded=False, model="test"),
        summary,
        value,
        ranking,
    )
    _, text, html = write_report(config.output_dir, config, [pick], datetime.now(UTC), {})
    assert "等 4 位作者" in text
    assert "等 3 个署名单位" in text
    assert "MIT CSAIL" not in text + html
    assert "MIT EECS" not in text + html
    assert "D. Author" not in text + html
    assert value.notes[0] not in text + html
    assert html.index(summary.tldr) < html.index("作者：")
    assert "https://project.example/" in text + html
    record = json.loads((config.output_dir / "digest.json").read_text("utf-8"))
    assert record["papers"][0]["paper"]["authors"] == paper.authors
    assert len(record["papers"][0]["details"]["affiliations"]) == 4
    assert len(record["papers"][0]["ranking"]["matches"]) == 4


def test_pipeline_relevance_gate_then_metadata_filter_then_ranking_and_top_k(
    config, summary, monkeypatch
):
    config.enrichment.enabled = config.ranking.enabled = True
    config.ranking.unlisted_policy = "exclude"
    config.selection.top_k = 1
    # 01: slightly more relevant but lower institution preference.
    # 02: initially below Top K, should win after institution ranking.
    # 03: famous institution but irrelevant. 04: excluded application.
    # 05: very relevant but a verified unlisted institution: filter before summary.
    ids = [f"2610.{i:05d}" for i in range(1, 6)]
    metadata_calls, summary_calls, jev_calls, messages = [], [], [], []

    def enrich(self, paper):
        metadata_calls.append(paper.id)
        institutions = {ids[0]: "ROBOTIS", ids[1]: "MIT", ids[4]: "Unlisted University"}
        return details(paper, institutions[paper.id])

    monkeypatch.setattr("arxiv_digest.enrichment.Enricher.enrich", enrich)

    def handler(request):
        if request.url.host == "export.arxiv.org":
            return httpx.Response(200, text=atom(ids))
        if request.url.host == "api.typesafe.ai":
            data = json.loads(request.content)
            id = data["state"]["title"].split()[-1]
            jev_calls.append(id)
            score = {ids[0]: 0.95, ids[1]: 0.9, ids[2]: 0.2, ids[3]: 0.99, ids[4]: 0.99}[id]
            return httpx.Response(
                200,
                json=jev_response(config, interest=score, exclusion=0.99 if id == ids[3] else 0),
            )
        raise AssertionError(f"Unexpected network endpoint: {request.url}")

    def summarize(self, paper):
        summary_calls.append(paper.id)
        return summary

    monkeypatch.setattr("arxiv_digest.clients.DeepSeekClient.summarize", summarize)
    from test_pipeline import Mailer

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        first = run(config, client, dry_run=True)
        first_report = json.loads((Path(first["output_dir"]) / "digest.json").read_text("utf-8"))
        audit = json.loads((Path(first["output_dir"]) / "ranking-audit.json").read_text("utf-8"))
        assert first_report["papers"][0]["paper"]["id"] == ids[1]
        assert set(metadata_calls) == {ids[0], ids[1], ids[4]}
        assert first["institution_filtered"] == 1
        assert summary_calls == [ids[1]]
        assert len(audit["papers"]) == 3
        assert not next(p for p in audit["papers"] if p["id"] == ids[4])[
            "passes_institution_filter"
        ]

        # A ranking change reuses decisions, metadata and summaries, then delivery
        # succeeds once. Another ranking change reconsiders the previously unsent
        # overflow, but cannot resend the already delivered paper.
        config.ranking.institution_weight = 0.3
        run(config, client, mailer_factory=lambda _: Mailer(messages))
        config.ranking.institution_weight = 0.4
        result = run(config, client, mailer_factory=lambda _: Mailer(messages))
        repeat = run(config, client, mailer_factory=lambda _: Mailer(messages))
    assert len(jev_calls) == 5
    assert len(metadata_calls) == 3
    assert summary_calls == [ids[1], ids[0]]
    assert len(messages) == 2
    assert result["emails_sent"] == 1
    assert repeat["emails_sent"] == 0
    assert ids[1] not in messages[1].get_body(preferencelist=("plain",)).get_content()


def test_high_relevance_bypass_protects_core_b_tier_papers_without_admitting_marginal_or_blocked(
    paper,
):
    from arxiv_digest.config import InstitutionRule

    settings = RankingSettings(
        enabled=True,
        institution_weight=0.25,
        min_institution_score=0.80,
        high_relevance_bypass=0.85,
        neutral_score=0.70,
        institutions=[
            InstitutionRule(name="Top Lab", score=1.0, aliases=["Top Lab"]),
            InstitutionRule(name="Solid B Lab", score=0.6, aliases=["Solid B Lab"]),
            InstitutionRule(name="Low Lab", score=0.3, aliases=["Low Lab"]),
        ],
    )
    marginal_b = rank_paper(paper, 0.72, details(paper, "Solid B Lab"), settings)
    core_b = rank_paper(paper, 0.90, details(paper, "Solid B Lab"), settings)
    core_low = rank_paper(paper, 0.98, details(paper, "Low Lab"), settings)
    core_unknown = rank_paper(paper, 0.95, None, settings)
    peripheral_top = rank_paper(paper, 0.70, details(paper, "Top Lab"), settings)

    assert not passes_institution_filter(marginal_b, settings)
    assert passes_institution_filter(core_b, settings)
    assert not passes_institution_filter(core_low, settings)
    assert passes_institution_filter(core_unknown, settings)
    # A 0.95 core paper with unknown affiliation (neutral=0.70) must beat a 0.70 S-tier paper.
    assert core_unknown.score > peripheral_top.score


def test_normalize_folds_diacritics_pdf_umlauts_and_curly_apostrophes():
    from arxiv_digest.ranking import normalize

    assert normalize("ETH Zürich") == normalize("ETH Zurich")
    assert normalize("Technische Universit¨ at Darmstadt") == normalize(
        "Technische Universität Darmstadt"
    )
    assert normalize("King’s College London") == normalize("King's College London")
    assert normalize("Technion – Israel") == normalize("Technion - Israel")
    # Preserve Japanese dakuten characters (non-Latin combining marks).
    assert normalize("ロボット工学が進化") == "ロボット工学が進化"


def test_strip_affiliation_noise_removes_country_suffixes_and_leading_by_without_losing_campuses():
    from arxiv_digest.ranking import clean_affiliation_query, strip_affiliation_noise

    assert clean_affiliation_query("VinUniversity, Vietnam") == "VinUniversity"
    assert (
        clean_affiliation_query("AIT Austrian Institute of Technology, Austria")
        == "AIT Austrian Institute of Technology"
    )
    assert (
        clean_affiliation_query("University of Arkansas, Fayetteville, USA")
        == "University of Arkansas, Fayetteville"
    )
    assert clean_affiliation_query("By Crux") == "Crux"
    # Preserve branch campuses and words merely starting with 'By' or containing 'by'.
    assert (
        clean_affiliation_query("The Chinese University of Hong Kong, Shenzhen, China")
        == "The Chinese University of Hong Kong, Shenzhen"
    )
    assert (
        clean_affiliation_query("The Chinese University of Hong Kong, Shenzhen")
        == "The Chinese University of Hong Kong, Shenzhen"
    )
    assert clean_affiliation_query("ByteDance Seed") == "ByteDance Seed"
    assert clean_affiliation_query("Woven by Toyota") == "Woven by Toyota"
    assert clean_affiliation_query("University of Singapore") == "University of Singapore"
    assert strip_affiliation_noise("VinUniversity, Vietnam") == strip_affiliation_noise(
        "VinUniversity"
    )
    assert strip_affiliation_noise("By Crux") == strip_affiliation_noise("Crux")
