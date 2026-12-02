from __future__ import annotations

import logging
import re
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from email.utils import parsedate_to_datetime
from html import unescape
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree.ElementTree import ParseError

import httpx
from bs4 import BeautifulSoup
from defusedxml import ElementTree as ET

from .config import ArxivSettings
from .http import RETRYABLE, RateLimiter, ServiceError, request
from .models import Paper

LOG = logging.getLogger(__name__)
NS = {
    "a": "http://www.w3.org/2005/Atom",
    "o": "http://a9.com/-/spec/opensearch/1.1/",
    "x": "http://arxiv.org/schemas/atom",
    "dc": "http://purl.org/dc/elements/1.1/",
    "oai": "http://www.openarchives.org/OAI/2.0/",
    "raw": "http://arxiv.org/OAI/arXivRaw/",
    "arx": "http://arxiv.org/OAI/arXiv/",
}
ARXIV_API_FALLBACK_STATUSES = RETRYABLE | {403}
OAI_PHYSICS_ARCHIVES = {
    "astro-ph",
    "cond-mat",
    "gr-qc",
    "hep-ex",
    "hep-lat",
    "hep-ph",
    "hep-th",
    "math-ph",
    "nlin",
    "nucl-ex",
    "nucl-th",
    "physics",
    "quant-ph",
}
MAX_OAI_PAGES = 20
MAX_OAI_GET_RECORDS = 30


class AnnouncementGapError(ServiceError):
    """A checkpoint cannot be recovered from verifiable dated announcements."""

    recovery_required = True


def normalize_id(value: str) -> str:
    value = unquote(value.strip())
    if "://" in value:
        value = urlsplit(value).path.removeprefix("/abs/")
    value = re.sub(r"v\d+$", "", value.removeprefix("arXiv:"))
    if not re.fullmatch(r"(?:\d{4}\.\d{4,5}|[a-zA-Z.-]+/\d{7})", value):
        raise ServiceError("arXiv: invalid paper identifier in feed")
    return value


def version_suffix(value: str) -> str:
    """Return a version only when the source explicitly supplies one."""
    match = re.search(r"(v\d+)$", unquote(value.strip()))
    return match[1] if match else ""


def clean(value: str) -> str:
    return " ".join(value.split())


class TextOnly(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def plain_html(value: str) -> str:
    parser = TextOnly()
    parser.feed(value)
    return clean(unescape(" ".join(parser.parts)))


def xml_root(text: str):
    try:
        return ET.fromstring(text)
    except ParseError:
        raise ServiceError("arXiv: malformed XML response") from None


def parse_atom(text: str) -> tuple[list[Paper], int, int]:
    root = xml_root(text)
    if root.tag != "{" + NS["a"] + "}feed":
        raise ServiceError("arXiv: expected an Atom feed")
    total_text = root.findtext("o:totalResults", namespaces=NS)
    if total_text is None:
        raise ServiceError("arXiv: missing totalResults; refusing an incomplete response")
    if not total_text.strip().isdigit():
        raise ServiceError("arXiv: invalid totalResults")
    papers = []
    entries = root.findall("a:entry", NS)
    for entry in entries:
        raw_id = entry.findtext("a:id", default="", namespaces=NS)
        if raw_id.endswith("/errors") or "api/errors" in raw_id:
            raise ServiceError("arXiv: query returned an API error entry")
        categories = [c.attrib.get("term", "") for c in entry.findall("a:category", NS)]
        primary = entry.find("x:primary_category", NS)
        if primary is not None and primary.attrib.get("term"):
            categories = list(dict.fromkeys([primary.attrib["term"], *categories]))
        paper = Paper(
            id=normalize_id(raw_id),
            title=clean(entry.findtext("a:title", default="", namespaces=NS)),
            abstract=clean(entry.findtext("a:summary", default="", namespaces=NS)),
            authors=[clean(a.text or "") for a in entry.findall("a:author/a:name", NS)],
            categories=categories,
            published=entry.findtext("a:published", default="", namespaces=NS),
            version=version_suffix(raw_id),
            updated=entry.findtext("a:updated", default="", namespaces=NS),
        )
        if not paper.title or not paper.abstract or not paper.published or not all(categories):
            raise ServiceError(
                "arXiv: entry missing title, abstract, publication date, or category"
            )
        if not categories:
            raise ServiceError("arXiv: entry missing category")
        if not paper.authors or not all(paper.authors):
            raise ServiceError("arXiv: entry missing author names")
        papers.append(paper)
    return papers, int(total_text), len(entries)


def parse_rss(text: str, *, include_cross_lists: bool) -> list[Paper]:
    root = xml_root(text)
    if root.tag != "rss" or root.find("channel") is None:
        raise ServiceError("arXiv: expected an RSS feed")
    papers = {}
    for entry in root.findall("channel/item"):
        kind = entry.findtext("x:announce_type", default="", namespaces=NS).strip()
        if kind not in {"new", "cross", "replace", "replace-cross"}:
            raise ServiceError("arXiv: missing or unknown announcement type")
        if kind.startswith("replace") or (kind == "cross" and not include_cross_lists):
            continue
        description = plain_html(entry.findtext("description", default=""))
        abstract = description.split("Abstract:", 1)[-1].strip()
        paper = Paper(
            id=normalize_id(entry.findtext("link", default="")),
            title=clean(entry.findtext("title", default="")),
            abstract=abstract,
            authors=[entry.findtext("dc:creator", default="", namespaces=NS)],
            categories=[c.text.strip() for c in entry.findall("category") if c.text],
            published=entry.findtext(
                "pubDate", default=root.findtext("channel/pubDate", default="")
            ),
            version=version_suffix(entry.findtext("link", default="")),
            updated=entry.findtext("a:updated", default="", namespaces=NS),
        )
        if not paper.title or not abstract:
            raise ServiceError("arXiv: RSS entry missing title or abstract")
        if paper.published:
            try:
                paper = Paper(
                    **{
                        **paper.to_dict(),
                        "published": parsedate_to_datetime(paper.published).isoformat(),
                    }
                )
            except (ValueError, TypeError):
                pass
        papers[paper.id] = paper
    return list(papers.values())


def category_matches(category: str, allowed: str) -> bool:
    return category == allowed or category.startswith(allowed + ".")


NEW_SECTIONS = {
    "new submissions": "new",
    "cross submissions": "cross",
    "replacement submissions": "replace",
}


class AnnouncementNotReady(ServiceError):
    def __init__(self, required: str, observed: dict[str, str]):
        super().__init__("arXiv: waiting for the scheduled announcement batch")
        self.required, self.observed = required, observed


class AnnouncementBatch(list):
    """Retain dated listing evidence even when the category contains zero papers."""

    def __init__(self, papers, dates):
        super().__init__(papers)
        self.announcement_dates = sorted(set(dates))


def parse_new_page(text: str) -> tuple[str, list[tuple[str, list[str], int]], int]:
    """Read /new's dated three-section page, including partial pagination slices."""
    soup = BeautifulSoup(text, "html.parser")
    headings = soup.find_all("h3")
    date_match = next(
        (
            match
            for heading in headings
            if (
                match := re.search(
                    r"Showing new listings for ([A-Za-z]+, \d{1,2} [A-Za-z]+ \d{4})",
                    heading.get_text(" ", strip=True),
                )
            )
        ),
        None,
    )
    if not date_match:
        raise ServiceError("arXiv /new: missing announcement date")
    try:
        announced = datetime.strptime(date_match[1], "%A, %d %B %Y").date().isoformat()
    except ValueError:
        raise ServiceError("arXiv /new: invalid announcement date") from None
    total_match = re.search(r"\bTotal of\s+([\d,]+)\s+entries\b", soup.get_text(" "))
    if not total_match:
        raise ServiceError("arXiv /new: missing total entry count")
    total = int(total_match[1].replace(",", ""))
    groups = []
    for heading in headings:
        label = heading.get_text(" ", strip=True)
        match = re.fullmatch(
            r"(New submissions|Cross submissions|Replacement submissions) "
            r"\(showing ([\d,]+) of ([\d,]+) entries\s*\)",
            label,
            re.I,
        )
        if not match:
            continue
        ids = []
        for element in heading.next_elements:
            if getattr(element, "name", None) == "h3":
                break
            if getattr(element, "name", None) == "dt":
                anchor = element.select_one('a[title="Abstract"]')
                if anchor is not None:
                    ids.append(normalize_id(urljoin("https://arxiv.org", anchor["href"])))
        shown, expected = (int(v.replace(",", "")) for v in match.groups()[1:])
        if len(ids) != shown or shown > expected or len(set(ids)) != len(ids):
            raise ServiceError("arXiv /new: truncated section or duplicate IDs")
        groups.append((NEW_SECTIONS[match[1].casefold()], ids, expected))
    if not groups and total:
        raise ServiceError("arXiv /new: missing submission sections")
    if len(soup.select('dt a[title="Abstract"]')) != sum(len(ids) for _, ids, _ in groups):
        raise ServiceError("arXiv /new: unrecognized submission section")
    return announced, groups, total


def parse_new_page_entries(text: str) -> dict[str, dict]:
    """Extract per-paper metadata from /list/<cat>/new HTML for official API fallback."""
    soup = BeautifulSoup(text, "html.parser")
    entries: dict[str, dict] = {}
    for dt in soup.find_all("dt"):
        anchor = dt.select_one('a[title="Abstract"]')
        if anchor is None or not anchor.get("href"):
            continue
        paper_id = normalize_id(urljoin("https://arxiv.org", anchor["href"]))
        dd = dt.find_next_sibling("dd")
        if dd is None:
            continue
        html_anchor = dt.select_one('a[title="View HTML"]')
        html_version = (
            version_suffix(html_anchor["href"]) if html_anchor and html_anchor.get("href") else ""
        )
        authors = [
            clean(a.get_text(" ")) for a in dd.select(".list-authors a") if clean(a.get_text(" "))
        ]
        title = ""
        title_el = dd.select_one(".list-title")
        if title_el is not None:
            for span in title_el.select("span.descriptor"):
                span.decompose()
            title = clean(title_el.get_text(" "))
        categories: list[str] = []
        subjects_el = dd.select_one(".list-subjects")
        if subjects_el is not None:
            for span in subjects_el.select("span.descriptor"):
                span.decompose()
            categories = list(
                dict.fromkeys(
                    re.findall(r"\(([A-Za-z-]+(?:\.[A-Za-z-]+)?)\)", subjects_el.get_text(" "))
                )
            )
        abstract = ""
        abstract_el = dd.select_one("p.mathjax")
        if abstract_el is not None:
            for link in abstract_el.select("a[href]"):
                if re.fullmatch(r"this\s+(?:https?|ftp)\s+url", clean(link.get_text(" ")), re.I):
                    link.replace_with(link["href"])
            abstract = clean(abstract_el.get_text(" "))
        entries[paper_id] = {
            "title": title,
            "abstract": abstract,
            "authors": authors,
            "categories": categories,
            "version": html_version,
        }
    return entries


def is_arxiv_api_outage(exc: ServiceError) -> bool:
    """True only for upstream HTTP/network unavailability, never for malformed/incomplete feeds."""
    return exc.retryable or exc.status_code in ARXIV_API_FALLBACK_STATUSES


def oai_set_spec(category: str) -> str:
    """Map an arXiv category or archive (e.g. cs.RO, quant-ph) to its OAI-PMH setSpec."""
    if "." in category:
        archive, sub = category.split(".", 1)
        group = "physics" if archive in OAI_PHYSICS_ARCHIVES else archive
        return f"{group}:{archive}:{sub}"
    if category in OAI_PHYSICS_ARCHIVES and category != "physics":
        return f"physics:{category}"
    return category


def _parse_oai_timestamp(value: str) -> str:
    try:
        dt = parsedate_to_datetime(value.strip())
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=UTC)
        return dt.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError, OverflowError):
        raise ServiceError("arXiv OAI-PMH: invalid version timestamp") from None


def _parse_oai_raw_authors(raw: str) -> list[str]:
    text = re.sub(r"\([^)]*\)", "", raw or "")
    text = re.sub(r"\s+and\s+", ", ", text, flags=re.I)
    return [clean(part) for part in text.split(",") if clean(part)]


def parse_oai_raw(
    text: str, *, html_authors: dict[str, list[str]] | None = None
) -> tuple[list[Paper], str]:
    """Parse OAI-PMH arXivRaw ListRecords or GetRecord XML with full URLs and exact timestamps."""
    root = xml_root(text)
    if root.tag != "{" + NS["oai"] + "}OAI-PMH":
        raise ServiceError("arXiv OAI-PMH: expected an OAI-PMH response")
    error = root.find("oai:error", NS)
    if error is not None:
        code = error.attrib.get("code", "unknown")
        if code == "noRecordsMatch":
            return [], ""
        raise ServiceError(f"arXiv OAI-PMH: error {code}")
    papers: list[Paper] = []
    for record in root.findall(".//oai:record", NS):
        header = record.find("oai:header", NS)
        if header is not None and header.attrib.get("status") == "deleted":
            continue
        raw = record.find(".//raw:arXivRaw", NS)
        if raw is None:
            continue
        paper_id = normalize_id(raw.findtext("raw:id", default="", namespaces=NS))
        versions = raw.findall("raw:version", NS)
        if not versions:
            raise ServiceError("arXiv OAI-PMH: record missing version history")
        published = _parse_oai_timestamp(
            versions[0].findtext("raw:date", default="", namespaces=NS)
        )
        updated = _parse_oai_timestamp(versions[-1].findtext("raw:date", default="", namespaces=NS))
        version = version_suffix(versions[-1].attrib.get("version", ""))
        title = clean(raw.findtext("raw:title", default="", namespaces=NS))
        abstract = clean(raw.findtext("raw:abstract", default="", namespaces=NS))
        categories = list(
            dict.fromkeys(clean(raw.findtext("raw:categories", default="", namespaces=NS)).split())
        )
        authors = (
            list(html_authors[paper_id])
            if html_authors and html_authors.get(paper_id)
            else _parse_oai_raw_authors(raw.findtext("raw:authors", default="", namespaces=NS))
        )
        if not title or not abstract or not published or not categories or not authors:
            raise ServiceError("arXiv OAI-PMH: record missing required metadata")
        papers.append(
            Paper(
                id=paper_id,
                title=title,
                abstract=abstract,
                authors=authors,
                categories=categories,
                published=published,
                version=version,
                updated=updated,
            )
        )
    token = clean(root.findtext(".//oai:resumptionToken", default="", namespaces=NS))
    return papers, token


def parse_oai_structured_authors(text: str) -> dict[str, list[str]]:
    """Parse structured author names from an OAI-PMH metadataPrefix=arXiv response."""
    root = xml_root(text)
    result: dict[str, list[str]] = {}
    for item in root.findall(".//arx:arXiv", NS):
        raw_id = item.findtext("arx:id", default="", namespaces=NS)
        if not raw_id:
            continue
        pid = normalize_id(raw_id)
        names = []
        for author in item.findall("arx:authors/arx:author", NS):
            parts = [
                clean(author.findtext(tag, default="", namespaces=NS))
                for tag in ("arx:forenames", "arx:keyname", "arx:suffix")
            ]
            full = " ".join(part for part in parts if part)
            if full:
                names.append(full)
        if names:
            result[pid] = names
    return result


def parse_rss_versions(text: str) -> dict[str, str]:
    """Extract explicit paper versions (vN) from arXiv RSS guid/description fields."""
    root = xml_root(text)
    if root.tag != "rss" or root.find("channel") is None:
        raise ServiceError("arXiv RSS: expected an RSS feed")
    versions: dict[str, str] = {}
    for entry in root.findall("channel/item"):
        guid = (entry.findtext("guid") or "").strip()
        match = re.search(r":([^:]+?)(v\d+)$", guid)
        if match:
            versions[normalize_id(match[1])] = match[2]
            continue
        desc = plain_html(entry.findtext("description", default=""))
        desc_match = re.search(r"arXiv:([^\s]+?)(v\d+)\b", desc)
        if desc_match:
            versions[normalize_id(desc_match[1])] = desc_match[2]
    return versions


def _fetch_oai_list_records(
    settings: ArxivSettings,
    client: httpx.Client,
    limiter: RateLimiter,
    *,
    category: str,
    since_date: str,
    until_date: str | None = None,
    html_authors: dict[str, list[str]] | None = None,
) -> dict[str, Paper]:
    records: dict[str, Paper] = {}
    params: dict[str, str] = {
        "verb": "ListRecords",
        "metadataPrefix": "arXivRaw",
        "set": oai_set_spec(category),
        "from": since_date,
    }
    if until_date:
        params["until"] = until_date
    for _ in range(MAX_OAI_PAGES):
        response = request(
            client,
            "GET",
            "https://oaipmh.arxiv.org/oai",
            service="arXiv OAI-PMH",
            limiter=limiter,
            attempts=settings.attempts,
            params=params,
        )
        page, token = parse_oai_raw(response.text, html_authors=html_authors)
        for paper in page:
            records[paper.id] = paper
        if not token:
            return records
        params = {"verb": "ListRecords", "resumptionToken": token}
    raise ServiceError("arXiv OAI-PMH: ListRecords exceeded pagination safety limit")


def _fetch_oai_list_structured_authors(
    settings: ArxivSettings,
    client: httpx.Client,
    limiter: RateLimiter,
    *,
    category: str,
    since_date: str,
    until_date: str | None = None,
) -> dict[str, list[str]]:
    authors: dict[str, list[str]] = {}
    params: dict[str, str] = {
        "verb": "ListRecords",
        "metadataPrefix": "arXiv",
        "set": oai_set_spec(category),
        "from": since_date,
    }
    if until_date:
        params["until"] = until_date
    for _ in range(MAX_OAI_PAGES):
        response = request(
            client,
            "GET",
            "https://oaipmh.arxiv.org/oai",
            service="arXiv OAI-PMH",
            limiter=limiter,
            attempts=2,
            params=params,
        )
        authors.update(parse_oai_structured_authors(response.text))
        root = xml_root(response.text)
        token_el = root.find("oai:ListRecords/oai:resumptionToken", NS)
        token = (token_el.text or "").strip() if token_el is not None else ""
        if not token:
            return authors
        params = {"verb": "ListRecords", "resumptionToken": token}
    return authors


def _fetch_api_via_oai(
    settings: ArxivSettings,
    client: httpx.Client,
    limiter: RateLimiter,
    *,
    start_time: datetime,
    end_time: datetime,
) -> list[Paper]:
    since_date = (start_time - timedelta(days=1)).date().isoformat()
    papers: dict[str, Paper] = {}
    for category in settings.categories:
        try:
            structured_authors = _fetch_oai_list_structured_authors(
                settings, client, limiter, category=category, since_date=since_date
            )
        except ServiceError:
            structured_authors = {}
        records = _fetch_oai_list_records(
            settings,
            client,
            limiter,
            category=category,
            since_date=since_date,
            html_authors=structured_authors,
        )
        for paper in records.values():
            try:
                published = datetime.fromisoformat(paper.published.replace("Z", "+00:00"))
            except ValueError:
                continue
            if published.tzinfo is None:
                published = published.replace(tzinfo=UTC)
            if not (start_time <= published.astimezone(UTC) <= end_time):
                continue
            if not settings.include_cross_lists and not any(
                category_matches(paper.categories[0], cat) for cat in settings.categories
            ):
                continue
            papers[paper.id] = paper
    if len(papers) > settings.max_candidates:
        raise ServiceError(
            f"arXiv: {len(papers)} candidates exceeds max_candidates={settings.max_candidates}; "
            "narrow categories/window or raise the limit"
        )
    ordered = sorted(papers.values(), key=lambda p: (p.published, p.id))
    LOG.info("Resolved %d papers in window via official arXiv OAI-PMH fallback", len(ordered))
    return ordered


def _fetch_oai_get_record(
    settings: ArxivSettings,
    client: httpx.Client,
    limiter: RateLimiter,
    *,
    paper_id: str,
    html_authors: dict[str, list[str]] | None = None,
) -> Paper:
    response = request(
        client,
        "GET",
        "https://oaipmh.arxiv.org/oai",
        service="arXiv OAI-PMH",
        limiter=limiter,
        attempts=settings.attempts,
        params={
            "verb": "GetRecord",
            "identifier": f"oai:arXiv.org:{paper_id}",
            "metadataPrefix": "arXivRaw",
        },
    )
    records, _ = parse_oai_raw(response.text, html_authors=html_authors)
    if len(records) != 1 or records[0].id != paper_id:
        raise ServiceError("arXiv OAI-PMH: missing or unexpected GetRecord metadata")
    paper = records[0]
    if not (html_authors and html_authors.get(paper_id)):
        try:
            structured = request(
                client,
                "GET",
                "https://oaipmh.arxiv.org/oai",
                service="arXiv OAI-PMH",
                limiter=limiter,
                attempts=2,
                params={
                    "verb": "GetRecord",
                    "identifier": f"oai:arXiv.org:{paper_id}",
                    "metadataPrefix": "arXiv",
                },
            )
            authors = parse_oai_structured_authors(structured.text).get(paper_id)
            if authors:
                paper = replace(paper, authors=authors)
        except ServiceError:
            pass
    return paper


def _fetch_html_rss_fallback(
    settings: ArxivSettings,
    client: httpx.Client,
    ids: list[str],
    requested: dict[str, str],
    limiter: RateLimiter,
    oai_context: dict,
) -> list[Paper]:
    """Secondary fallback when both Atom API and OAI-PMH are unavailable."""
    html_entries: dict[str, dict] = oai_context.get("html_entries") or {}
    announced = oai_context.get("announced", "")
    categories = oai_context.get("categories") or settings.categories
    rss_versions: dict[str, str] = {}
    try:
        rss_url = "https://rss.arxiv.org/rss/" + "+".join(categories)
        rss_text = request(
            client, "GET", rss_url, service="arXiv RSS", limiter=limiter, attempts=settings.attempts
        ).text
        rss_versions = parse_rss_versions(rss_text)
    except ServiceError:
        rss_versions = {}
    papers: list[Paper] = []
    for raw_id in ids:
        pid = normalize_id(raw_id)
        entry = html_entries.get(pid)
        if not entry:
            raise ServiceError("arXiv /new fallback: missing HTML metadata entry")
        version = rss_versions.get(pid) or entry.get("version", "")
        if requested[pid] and version != requested[pid]:
            raise ServiceError("arXiv /new fallback: requested paper version mismatch")
        if (
            not entry.get("title")
            or not entry.get("abstract")
            or not entry.get("authors")
            or not entry.get("categories")
            or not announced
        ):
            raise ServiceError("arXiv /new fallback: incomplete HTML metadata entry")
        papers.append(
            Paper(
                id=pid,
                title=entry["title"],
                abstract=entry["abstract"],
                authors=entry["authors"],
                categories=entry["categories"],
                published=announced,
                version=version,
                updated=announced,
            )
        )
    return papers


def _fetch_fallback_by_ids(
    settings: ArxivSettings,
    client: httpx.Client,
    ids: list[str],
    requested: dict[str, str],
    limiter: RateLimiter,
    *,
    oai_context: dict | None,
    original_error: ServiceError,
) -> list[Paper]:
    wanted_order = [normalize_id(id) for id in ids]
    wanted_set = set(wanted_order)
    html_entries: dict[str, dict] = (oai_context or {}).get("html_entries") or {}
    html_authors = {
        pid: entry["authors"] for pid, entry in html_entries.items() if entry.get("authors")
    }
    try:
        collected: dict[str, Paper] = {}
        if oai_context and oai_context.get("announced"):
            announced = oai_context["announced"]
            categories = oai_context.get("categories") or settings.categories
            for category in categories:
                collected.update(
                    _fetch_oai_list_records(
                        settings,
                        client,
                        limiter,
                        category=category,
                        since_date=announced,
                        html_authors=html_authors,
                    )
                )
            missing = [pid for pid in wanted_order if pid not in collected]
            if len(missing) > 10:
                prev_day = (date.fromisoformat(announced) - timedelta(days=1)).isoformat()
                for category in categories:
                    for pid, paper in _fetch_oai_list_records(
                        settings,
                        client,
                        limiter,
                        category=category,
                        since_date=prev_day,
                        until_date=announced,
                        html_authors=html_authors,
                    ).items():
                        collected.setdefault(pid, paper)
                missing = [pid for pid in wanted_order if pid not in collected]
            if len(missing) > MAX_OAI_GET_RECORDS:
                raise ServiceError(
                    f"arXiv OAI-PMH: {len(missing)} papers absent from batch listing"
                )
            for pid in missing:
                collected[pid] = _fetch_oai_get_record(
                    settings, client, limiter, paper_id=pid, html_authors=html_authors
                )
        elif len(wanted_order) <= MAX_OAI_GET_RECORDS:
            for pid in wanted_order:
                collected[pid] = _fetch_oai_get_record(
                    settings, client, limiter, paper_id=pid, html_authors=html_authors
                )
        else:
            since = (datetime.now(UTC).date() - timedelta(days=settings.lookback_days)).isoformat()
            for category in settings.categories:
                collected.update(
                    _fetch_oai_list_records(
                        settings,
                        client,
                        limiter,
                        category=category,
                        since_date=since,
                        html_authors=html_authors,
                    )
                )
            missing = [pid for pid in wanted_order if pid not in collected]
            if len(missing) > MAX_OAI_GET_RECORDS:
                raise ServiceError(
                    f"arXiv OAI-PMH: {len(missing)} papers absent from recent listing"
                )
            for pid in missing:
                collected[pid] = _fetch_oai_get_record(
                    settings, client, limiter, paper_id=pid, html_authors=html_authors
                )
        if not wanted_set.issubset(collected):
            raise ServiceError("arXiv OAI-PMH: missing papers in fallback metadata")
        papers = [collected[pid] for pid in wanted_order]
    except ServiceError as oai_exc:
        if oai_context and html_entries and wanted_set.issubset(html_entries):
            LOG.warning(
                "arXiv OAI-PMH fallback unavailable (%s); trying /new HTML + RSS fallback", oai_exc
            )
            try:
                papers = _fetch_html_rss_fallback(
                    settings, client, ids, requested, limiter, oai_context
                )
                LOG.info("Resolved %d papers via /new HTML + RSS fallback", len(papers))
                return papers
            except ServiceError:
                pass
        raise original_error from None
    if any(requested[p.id] and p.version != requested[p.id] for p in papers):
        raise ServiceError("arXiv OAI-PMH: requested paper version does not match metadata")
    LOG.info("Resolved %d papers via official arXiv OAI-PMH fallback", len(papers))
    return papers


def fetch_new(
    settings: ArxivSettings,
    client: httpx.Client,
    limiter: RateLimiter,
    *,
    announcement_not_before: str | None = None,
) -> list[Paper]:
    discovered, announcements, html_entries = {}, {}, {}
    for category in settings.categories:
        offset, total, announced = 0, None, None
        section_ids, section_totals, seen = {}, {}, set()
        while True:
            response = request(
                client,
                "GET",
                f"https://arxiv.org/list/{category}/new",
                service="arXiv new",
                limiter=limiter,
                attempts=settings.attempts,
                params={"skip": offset, "show": 2000},
            )
            day, groups, count = parse_new_page(response.text)
            announcements[category] = day
            if announcement_not_before and day < announcement_not_before:
                raise AnnouncementNotReady(announcement_not_before, announcements)
            if count > 30000:
                raise ServiceError("arXiv /new: announcement exceeds the 30000-entry scan limit")
            if total is not None and (total != count or announced != day):
                raise ServiceError("arXiv /new: batch changed during pagination; rerun")
            total, announced = count, day
            html_entries.update(parse_new_page_entries(response.text))
            page_count = 0
            for kind, ids, expected in groups:
                if kind in section_totals and section_totals[kind] != expected:
                    raise ServiceError("arXiv /new: section changed during pagination; rerun")
                if seen.intersection(ids):
                    raise ServiceError("arXiv /new: repeated IDs during pagination")
                section_totals[kind] = expected
                section_ids.setdefault(kind, []).extend(ids)
                seen.update(ids)
                page_count += len(ids)
            if offset + page_count > total or (not page_count and offset < total):
                raise ServiceError("arXiv /new: invalid pagination count")
            offset += page_count
            if offset == total:
                break
        if any(len(section_ids[kind]) != expected for kind, expected in section_totals.items()):
            raise ServiceError("arXiv /new: incomplete submission section")
        for kind, ids in section_ids.items():
            if kind == "cross" and not settings.include_cross_lists:
                continue
            for id in ids:
                previous = discovered.get(id)
                # One paper can be listed in several subscribed categories.
                priority = {"new": 0, "cross": 1, "replace": 2}
                if previous and previous[0] != announced:
                    raise ServiceError("arXiv /new: category announcement dates disagree")
                if not previous or priority[kind] < priority[previous[1]]:
                    discovered[id] = (announced, kind)
    if len(discovered) > settings.max_candidates:
        raise ServiceError("arXiv /new: candidate limit exceeded")
    oai_context = {
        "categories": list(settings.categories),
        "announced": min(announcements.values(), default=""),
        "html_entries": html_entries,
    }
    papers = []
    for paper in fetch_by_ids(settings, client, list(discovered), limiter, oai_context=oai_context):
        day, kind = discovered[paper.id]
        if not settings.include_cross_lists and not any(
            category_matches(paper.categories[0], category) for category in settings.categories
        ):
            continue
        if kind == "replace" and not paper.version:
            raise ServiceError("arXiv /new: replacement metadata has no explicit version")
        papers.append(replace(paper, announced=day, announcement_type=kind))
    return AnnouncementBatch(papers, announcements.values())


def parse_latest_listing(text: str) -> tuple[str, list[str]]:
    soup = BeautifulSoup(text, "html.parser")
    heading = soup.find("h3")
    if heading is None:
        raise ServiceError("arXiv: latest listing missing an announcement date")
    label = heading.get_text(" ", strip=True)
    date_match = re.search(r"[A-Z][a-z]{2}, \d{1,2} [A-Z][a-z]{2} \d{4}", label)
    count_match = re.search(r"of\s+(\d+)\s+entries", label)
    if not date_match or not count_match:
        raise ServiceError("arXiv: unrecognized latest announcement header")
    date = datetime.strptime(date_match[0], "%a, %d %b %Y").date().isoformat()
    # arXiv places the date heading INSIDE its <dl>. find_next('dl') would
    # silently select the following day's papers.
    listing = heading.find_parent("dl") or heading.find_next("dl")
    if listing is None:
        raise ServiceError("arXiv: announcement list missing")
    ids = [
        normalize_id(urljoin("https://arxiv.org", a["href"]))
        for a in listing.select('dt a[title="Abstract"]')
    ]
    if len(ids) != int(count_match[1]) or len(set(ids)) != len(ids):
        raise ServiceError("arXiv: latest batch is truncated or contains duplicate IDs")
    return date, ids


def parse_recent_page(text: str) -> tuple[list[tuple[str, list[str], int]], int]:
    """Parse dated groups, allowing a batch to span listing pages.

    Monthly listings deliberately are not accepted: arXiv exposes no exact
    daily announcement boundaries there, only in the dated recent listing.
    """
    soup = BeautifulSoup(text, "html.parser")
    total_match = re.search(r"\bTotal of\s+([\d,]+)\s+entries\b", soup.get_text(" "))
    if not total_match:
        raise ServiceError("arXiv: recent listing missing total entry count")
    total = int(total_match[1].replace(",", ""))
    groups = []
    for heading in soup.find_all("h3"):
        label = heading.get_text(" ", strip=True)
        date_match = re.search(r"[A-Z][a-z]{2}, \d{1,2} [A-Z][a-z]{2} \d{4}", label)
        if not date_match:
            continue
        count_match = re.search(r"showing\s+(\d+)\s+of\s+(\d+)\s+entries", label)
        if not count_match:
            raise ServiceError("arXiv: unrecognized recent announcement header")
        announced = datetime.strptime(date_match[0], "%a, %d %b %Y").date().isoformat()
        ids = []
        # A heading can be inside or before a <dl>; stop at the next date rather
        # than accidentally collecting a following day's entries.
        for element in heading.next_elements:
            if getattr(element, "name", None) == "h3":
                break
            if getattr(element, "name", None) == "dt":
                anchor = element.select_one('a[title="Abstract"]')
                if anchor is not None:
                    ids.append(normalize_id(urljoin("https://arxiv.org", anchor["href"])))
        shown, expected = map(int, count_match.groups())
        if len(ids) != shown or shown > expected or len(set(ids)) != len(ids):
            raise ServiceError("arXiv: recent page is truncated or contains duplicate IDs")
        groups.append((announced, ids, expected))
    if not groups or total <= 0:
        raise ServiceError("arXiv: recent listing has no verifiable dated announcements")
    return groups, total


def fetch_recent_announcements(
    settings: ArxivSettings, client: httpx.Client, category: str, limiter: RateLimiter
) -> dict[str, list[str]]:
    """Read the entire available recent history without silently clipping a day."""
    batches: dict[str, list[str]] = {}
    totals: dict[str, int] = {}
    seen = set()
    offset, expected_total = 0, None
    while True:
        response = request(
            client,
            "GET",
            f"https://arxiv.org/list/{category}/recent",
            service="arXiv recent catch-up",
            limiter=limiter,
            attempts=settings.attempts,
            params={"skip": offset, "show": 2000},
        )
        groups, total = parse_recent_page(response.text)
        if total > 30000:
            raise ServiceError("arXiv: recent history exceeds the 30000-entry recovery limit")
        if expected_total is not None and expected_total != total:
            raise ServiceError("arXiv: recent result set changed during pagination; rerun")
        expected_total = total
        page_count = 0
        for announced, ids, count in groups:
            if announced in totals and totals[announced] != count:
                raise ServiceError("arXiv: announcement batch changed during pagination; rerun")
            totals[announced] = count
            if seen.intersection(ids):
                raise ServiceError("arXiv: duplicate IDs during recent pagination; rerun")
            seen.update(ids)
            batches.setdefault(announced, []).extend(ids)
            page_count += len(ids)
        if not page_count or offset + page_count > total:
            raise ServiceError("arXiv: invalid recent pagination entry count")
        offset += page_count
        if offset == total:
            break
    if any(len(ids) != totals[announced] for announced, ids in batches.items()):
        raise ServiceError("arXiv: recent announcement batch is truncated; refusing recovery")
    return batches


def catch_up_ids(
    settings: ArxivSettings, client: httpx.Client, category: str, limiter: RateLimiter, since: str
) -> dict[str, str]:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", since):
        raise ServiceError("arXiv: invalid announcement checkpoint; expected YYYY-MM-DD")
    try:
        checkpoint = date.fromisoformat(since)
    except ValueError:
        raise ServiceError("arXiv: invalid announcement checkpoint date") from None
    batches = fetch_recent_announcements(settings, client, category, limiter)
    newest, oldest = max(batches), min(batches)
    if since >= newest:
        # Keep the latest batch available for a new recipient. Delivery history,
        # not a source checkpoint, decides which individual papers are eligible.
        dates = [newest]
    else:
        if (date.fromisoformat(newest) - checkpoint).days > settings.catch_up_max_days:
            raise AnnouncementGapError(
                "arXiv: announcement gap exceeds catch_up_max_days; "
                "use an explicit API-window recovery before resetting the checkpoint"
            )
        if since < oldest:
            raise AnnouncementGapError(
                "arXiv: checkpoint predates available recent announcement history; "
                "exact daily catch-up cannot be verified. Recover with API mode explicitly "
                "before resetting the checkpoint; submission dates are not announcement dates"
            )
        dates = sorted(announced for announced in batches if announced > since)
    return {id: announced for announced in dates for id in batches[announced]}


def fetch_by_ids(
    settings: ArxivSettings,
    client: httpx.Client,
    ids: list[str],
    limiter: RateLimiter | None = None,
    *,
    oai_context: dict | None = None,
) -> list[Paper]:
    """Fetch complete API metadata, including explicit versions, for known IDs."""
    if not ids:
        return []
    if len(ids) > settings.max_candidates:
        raise ServiceError("arXiv: requested IDs exceed max_candidates")
    ids = [normalize_id(id) + version_suffix(id) for id in ids]
    requested = {normalize_id(id): version_suffix(id) for id in ids}
    if len(requested) != len(ids):
        raise ServiceError("arXiv: duplicate requested paper IDs")
    limiter = limiter or RateLimiter(settings.request_interval_seconds)
    papers = []
    for start in range(0, len(ids), settings.page_size):
        batch = ids[start : start + settings.page_size]
        try:
            response = request(
                client,
                "GET",
                "https://export.arxiv.org/api/query",
                service="arXiv API",
                limiter=limiter,
                attempts=settings.attempts,
                params={"id_list": ",".join(batch), "max_results": len(batch)},
            )
        except ServiceError as exc:
            if not is_arxiv_api_outage(exc):
                raise
            LOG.warning(
                "arXiv API unavailable (%s); falling back to official OAI-PMH metadata", exc
            )
            papers.extend(
                _fetch_fallback_by_ids(
                    settings,
                    client,
                    ids[start:],
                    requested,
                    limiter,
                    oai_context=oai_context,
                    original_error=exc,
                )
            )
            return papers
        page, total, count = parse_atom(response.text)
        if (
            {p.id for p in page} != {normalize_id(id) for id in batch}
            or count != len(batch)
            or len(page) != len(batch)
            or total != len(batch)
        ):
            raise ServiceError("arXiv: missing or unexpected papers in batch metadata")
        if any(requested[p.id] and p.version != requested[p.id] for p in page):
            raise ServiceError("arXiv: requested paper version does not match returned metadata")
        papers.extend(page)
    return papers


def fetch_latest(
    settings: ArxivSettings, client: httpx.Client, limiter: RateLimiter, *, since: str | None = None
) -> list[Paper]:
    announced: dict[str, str] = {}
    for category in settings.categories:
        if getattr(settings, "catch_up", False) and since:
            for id, announced_date in catch_up_ids(
                settings, client, category, limiter, since
            ).items():
                announced[id] = max(announced_date, announced.get(id, ""))
            continue
        response = request(
            client,
            "GET",
            f"https://arxiv.org/list/{category}/recent",
            service="arXiv latest",
            limiter=limiter,
            attempts=settings.attempts,
            params={"skip": 0, "show": 2000},
        )
        date, ids = parse_latest_listing(response.text)
        for id in ids:
            announced[id] = max(date, announced.get(id, ""))
    if len(announced) > settings.max_candidates:
        raise ServiceError("arXiv: latest batch exceeds max_candidates")
    papers = []
    for paper in fetch_by_ids(settings, client, list(announced), limiter):
        if not settings.include_cross_lists and not any(
            category_matches(paper.categories[0], c) for c in settings.categories
        ):
            continue
        papers.append(replace(paper, announced=announced[paper.id]))
    return papers


def fetch_papers(
    settings: ArxivSettings,
    client: httpx.Client,
    *,
    now: datetime | None = None,
    since: str | None = None,
    announcement_not_before: str | None = None,
) -> list[Paper]:
    limiter = RateLimiter(settings.request_interval_seconds)
    if settings.source == "new":
        return fetch_new(settings, client, limiter, announcement_not_before=announcement_not_before)
    if settings.source == "latest":
        return fetch_latest(settings, client, limiter, since=since)
    if settings.source == "rss":
        url = "https://rss.arxiv.org/rss/" + "+".join(settings.categories)
        text = request(
            client, "GET", url, service="arXiv RSS", limiter=limiter, attempts=settings.attempts
        ).text
        papers = parse_rss(text, include_cross_lists=settings.include_cross_lists)
        if len(papers) > settings.max_candidates:
            raise ServiceError("arXiv: candidate limit exceeded; raise max_candidates")
        # RSS is an announcement/discovery feed: dc:creator may combine all
        # authors in one string and pubDate is not the original submission date.
        # Resolve its filtered IDs through the API before screening or reporting.
        return fetch_by_ids(settings, client, [paper.id for paper in papers], limiter)

    now = (now or datetime.now(UTC)).astimezone(UTC)
    # Submission time precedes public announcement. A rolling window covers that delay,
    # weekends, and several missed runs; cache + reviewed history prevent repeated bills.
    start_time = now - timedelta(days=settings.lookback_days)
    archives = {
        "cs",
        "math",
        "stat",
        "eess",
        "econ",
        "physics",
        "q-bio",
        "q-fin",
        "astro-ph",
        "cond-mat",
        "nlin",
    }
    cats = " OR ".join(
        f"cat:{cat}.*" if cat in archives else f"cat:{cat}" for cat in settings.categories
    )
    dates = f"submittedDate:[{start_time:%Y%m%d%H%M} TO {now:%Y%m%d%H%M}]"
    query = f"({cats}) AND {dates}"
    papers: dict[str, Paper] = {}
    offset = 0
    expected_total = None
    seen_ids: set[str] = set()
    while True:
        try:
            response = request(
                client,
                "GET",
                "https://export.arxiv.org/api/query",
                service="arXiv API",
                limiter=limiter,
                attempts=settings.attempts,
                params={
                    "search_query": query,
                    "start": offset,
                    "max_results": settings.page_size,
                    "sortBy": "submittedDate",
                    "sortOrder": "ascending",
                },
            )
        except ServiceError as exc:
            if not is_arxiv_api_outage(exc):
                raise
            LOG.warning(
                "arXiv API unavailable (%s); falling back to official OAI-PMH window recovery",
                exc,
            )
            try:
                return _fetch_api_via_oai(
                    settings, client, limiter, start_time=start_time, end_time=now
                )
            except ServiceError:
                raise exc from None
        page, total, count = parse_atom(response.text)
        if total > settings.max_candidates:
            raise ServiceError(
                f"arXiv: {total} candidates exceeds max_candidates={settings.max_candidates}; "
                "narrow categories/window or raise the limit"
            )
        if expected_total is not None and total != expected_total:
            raise ServiceError("arXiv: result set changed during pagination; rerun to avoid gaps")
        expected_total = total
        if not count and offset < total:
            raise ServiceError("arXiv: empty page before the end of results; rerun later")
        for paper in page:
            if paper.id in seen_ids:
                raise ServiceError("arXiv: repeated entry during pagination; rerun to avoid gaps")
            seen_ids.add(paper.id)
            if not settings.include_cross_lists and not any(
                category_matches(paper.categories[0], cat) for cat in settings.categories
            ):
                continue
            papers[paper.id] = paper
        offset += count
        if offset >= total:
            break
    return list(papers.values())
