from datetime import UTC, datetime

import httpx
import pytest
from conftest import atom
from defusedxml.common import DefusedXmlException

from arxiv_digest.arxiv import (
    fetch_by_ids,
    fetch_papers,
    normalize_id,
    oai_set_spec,
    parse_atom,
    parse_new_page_entries,
    parse_rss,
)
from arxiv_digest.http import ServiceError


@pytest.mark.parametrize(
    "value,expected",
    [
        ("http://arxiv.org/abs/2610.12345v3", "2610.12345"),
        ("arXiv:2610.1234v1", "2610.1234"),
        ("https://arxiv.org/abs/hep-th/9901001v2", "hep-th/9901001"),
    ],
)
def test_normalize_id(value, expected):
    assert normalize_id(value) == expected


@pytest.mark.parametrize("value", ["https://evil.test/paper", "../file", "", "2610.12345/script"])
def test_reject_invalid_ids(value):
    with pytest.raises(ServiceError):
        normalize_id(value)


def test_full_pagination_and_fixed_window(config):
    offsets = []
    queries = []

    def handler(request):
        offset = int(request.url.params["start"])
        offsets.append(offset)
        queries.append(request.url.params["search_query"])
        return httpx.Response(200, text=atom([f"2610.{offset + 1:05}v1"], total=3))

    config.arxiv.page_size = 1
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        papers = fetch_papers(config.arxiv, client, now=datetime(2026, 10, 24, tzinfo=UTC))
    assert offsets == [0, 1, 2]
    assert len(papers) == 3
    assert all("submittedDate:[202610170000 TO 202610240000]" in q for q in queries)


@pytest.mark.parametrize("case", ["over_limit", "empty_page", "changed_total"])
def test_refuse_incomplete_candidate_set(config, case):
    count = 0

    def handler(_):
        nonlocal count
        count += 1
        if case == "over_limit":
            return httpx.Response(200, text=atom(["2610.00001"], total=10001))
        if case == "empty_page":
            return httpx.Response(200, text=atom([], total=2))
        return httpx.Response(200, text=atom([f"2610.{count:05}"], total=count + 1))

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(ServiceError):
            fetch_papers(config.arxiv, client)


def test_atom_missing_metadata_fails():
    with pytest.raises(ServiceError):
        parse_atom('<feed xmlns="http://www.w3.org/2005/Atom"></feed>')


def rss_item(id, kind):
    return f"""<item><link>https://arxiv.org/abs/{id}</link><title>Paper</title>
    <description>&lt;p&gt;arXiv:{id} Announce Type: {kind}&lt;/p&gt;
    &lt;p&gt;Abstract: Actual abstract.&lt;/p&gt;</description>
    <arxiv:announce_type>{kind}</arxiv:announce_type><category>cs.AI</category></item>"""


def test_rss_dedup_and_skip_replacements():
    body = "".join(
        [
            rss_item("2610.00001v1", "new"),
            rss_item("2610.00001", "cross"),
            rss_item("2610.00002", "replace"),
            rss_item("2610.00003", "cross"),
        ]
    )
    xml = '<rss xmlns:arxiv="http://arxiv.org/schemas/atom"><channel>' + body + "</channel></rss>"
    papers = parse_rss(xml, include_cross_lists=True)
    assert [p.id for p in papers] == ["2610.00001", "2610.00003"]
    assert papers[0].abstract == "Actual abstract."
    assert len(parse_rss(xml, include_cross_lists=False)) == 1


def test_xml_external_entities_are_blocked():
    xml = '<!DOCTYPE rss [<!ENTITY x SYSTEM "file:///etc/passwd">]><rss>&x;</rss>'
    with pytest.raises(DefusedXmlException):
        parse_rss(xml, include_cross_lists=True)


def test_repeated_page_fails_instead_of_skipping_papers(config):
    def handler(_):
        return httpx.Response(200, text=atom(["2610.00001"], total=2))

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(ServiceError, match="repeated entry"):
            fetch_papers(config.arxiv, client)


def test_primary_category_is_used_for_crosslist_filter(config):
    text = atom(["2610.00001"]).replace(
        '<category term="cs.AI"/>',
        '<category term="cs.AI"/><category term="cs.CL"/>'
        '<primary_category xmlns="http://arxiv.org/schemas/atom" term="cs.CL"/>',
    )
    config.arxiv.categories = ["cs.AI"]
    config.arxiv.include_cross_lists = False
    with httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(200, text=text))) as c:
        assert fetch_papers(config.arxiv, c) == []


def test_malformed_xml_gives_clear_service_error():
    with pytest.raises(ServiceError, match="malformed XML"):
        parse_atom("<feed")


def test_arxiv_429_retries_up_to_five_attempts_with_backoff(config, monkeypatch):
    from arxiv_digest.http import RateLimiter, retry_delay

    assert config.arxiv.attempts == 5
    assert retry_delay(None, 0, status_code=429) >= 5.0
    assert retry_delay("2", 0, status_code=429) >= 5.0
    assert retry_delay("25", 0, status_code=429) == pytest.approx(25.0)

    backoffs = []
    monkeypatch.setattr(RateLimiter, "backoff", lambda _self, d: backoffs.append(d))
    calls = 0

    def handler(_request):
        nonlocal calls
        calls += 1
        if calls < 5:
            return httpx.Response(429)
        return httpx.Response(200, text=atom(["2610.00001v1"]))

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        papers = fetch_papers(config.arxiv, client)
    assert calls == 5
    assert len(backoffs) == 4
    assert [p.id for p in papers] == ["2610.00001"]


@pytest.mark.parametrize(
    "category,expected",
    [
        ("cs.RO", "cs:cs:RO"),
        ("cs", "cs"),
        ("stat.ML", "stat:stat:ML"),
        ("eess.SY", "eess:eess:SY"),
        ("math.OC", "math:math:OC"),
        ("physics.optics", "physics:physics:optics"),
        ("physics", "physics"),
        ("astro-ph.CO", "physics:astro-ph:CO"),
        ("quant-ph", "physics:quant-ph"),
        ("cond-mat.mes-hall", "physics:cond-mat:mes-hall"),
    ],
)
def test_oai_set_spec_maps_all_arxiv_archives(category, expected):
    assert oai_set_spec(category) == expected


def _oai_raw_xml(records, *, token=""):
    items = []
    for pid, title, abstract, cats, versions, authors in records:
        ver_xml = "".join(
            f'<version version="{ver}"><date>{dt}</date></version>' for ver, dt in versions
        )
        items.append(
            "<record>"
            f"<header><identifier>oai:arXiv.org:{pid}</identifier></header>"
            "<metadata><arXivRaw xmlns='http://arxiv.org/OAI/arXivRaw/'>"
            f"<id>{pid}</id><authors>{authors}</authors><title>{title}</title>"
            f"<categories>{cats}</categories><abstract>{abstract}</abstract>"
            f"{ver_xml}</arXivRaw></metadata></record>"
        )
    tok = f"<resumptionToken>{token}</resumptionToken>" if token else "<resumptionToken/>"
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/">'
        f"<ListRecords>{''.join(items)}{tok}</ListRecords></OAI-PMH>"
    )


def _rich_new_page():
    return """
    <h3>Showing new listings for Wednesday, 2 December 2026</h3>
    <div class='paging'>Total of 2 entries</div>
    <dl id="articles">
      <h3>New submissions (showing 1 of 1 entries)</h3>
      <dt><a title="Abstract" href="/abs/2612.00082">arXiv:2612.00082</a></dt>
      <dd><div class="meta">
        <div class="list-title"><span class="descriptor">Title:</span> Humanoid Walking</div>
        <div class="list-authors"><a>X-Era AI Lab Team</a>, <a>Alice Smith</a></div>
        <div class="list-subjects"><span class="descriptor">Subjects:</span>
          <span class="primary-subject">Robotics (cs.RO)</span>; AI (cs.AI)</div>
        <p class="mathjax">Code at <a href="https://example.org/walk">this https URL</a>.</p>
      </div></dd>
      <h3>Replacement submissions (showing 1 of 1 entries)</h3>
      <dt><a title="Abstract" href="/abs/2406.08946">arXiv:2406.08946</a>
        [<a href="https://arxiv.org/html/2406.08946v2" title="View HTML">html</a>]</dt>
      <dd><div class="meta">
        <div class="list-title"><span class="descriptor">Title:</span> Dual Carrying</div>
        <div class="list-authors"><a>Bob Lee</a></div>
        <div class="list-subjects"><span class="descriptor">Subjects:</span>
          <span class="primary-subject">Robotics (cs.RO)</span></div>
        <p class="mathjax">Updated abstract with https://example.org/carry.</p>
      </div></dd>
    </dl>
    """


def test_new_source_falls_back_to_oai_pmh_on_api_403_with_exact_fidelity(config):
    config.arxiv.source = "new"
    config.arxiv.categories = ["cs.RO"]
    oai_calls = []

    def handler(request):
        if request.url.host == "arxiv.org":
            return httpx.Response(200, text=_rich_new_page())
        if request.url.host == "export.arxiv.org":
            return httpx.Response(403, text="403 Forbidden")
        assert request.url.host == "oaipmh.arxiv.org"
        oai_calls.append(dict(request.url.params))
        if request.url.params.get("verb") == "ListRecords":
            if "resumptionToken" not in request.url.params:
                return httpx.Response(
                    200,
                    text=_oai_raw_xml(
                        [
                            (
                                "2612.00082",
                                "Humanoid Walking",
                                "Code at https://example.org/walk.",
                                "cs.RO cs.AI",
                                [("v1", "Tue, 01 Dec 2026 10:00:00 GMT")],
                                "Era AI Lab Team, Alice Smith",
                            )
                        ],
                        token="page-2",
                    ),
                )
            return httpx.Response(200, text=_oai_raw_xml([]))
        assert request.url.params.get("verb") == "GetRecord"
        return httpx.Response(
            200,
            text=_oai_raw_xml(
                [
                    (
                        "2406.08946",
                        "Dual Carrying",
                        "Updated abstract with https://example.org/carry.",
                        "cs.RO",
                        [
                            ("v1", "Thu, 13 Jun 2024 09:17:10 GMT"),
                            ("v2", "Mon, 30 Nov 2026 13:30:25 GMT"),
                        ],
                        "Bob Lee",
                    )
                ]
            ).replace("ListRecords", "GetRecord"),
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        papers = fetch_papers(config.arxiv, client)
    by_id = {p.id: p for p in papers}
    assert set(by_id) == {"2612.00082", "2406.08946"}
    assert by_id["2612.00082"].authors == ["X-Era AI Lab Team", "Alice Smith"]
    assert by_id["2612.00082"].abstract == "Code at https://example.org/walk."
    assert by_id["2612.00082"].published == "2026-12-01T10:00:00Z"
    assert by_id["2612.00082"].version == "v1"
    assert by_id["2406.08946"].announcement_type == "replace"
    assert by_id["2406.08946"].tracking_id == "2406.08946@v2"
    assert by_id["2406.08946"].published == "2024-06-13T09:17:10Z"
    assert by_id["2406.08946"].updated == "2026-11-30T13:30:25Z"
    assert len(oai_calls) == 3  # 2 ListRecords pages + 1 GetRecord for missing replacement


def test_new_source_falls_back_to_html_and_rss_when_both_api_and_oai_fail(config):
    config.arxiv.source = "new"
    config.arxiv.categories = ["cs.RO"]
    rss = (
        '<rss xmlns:arxiv="http://arxiv.org/schemas/atom"><channel>'
        "<item><guid>oai:arXiv.org:2612.00082v1</guid></item>"
        "<item><guid>oai:arXiv.org:2406.08946v2</guid></item>"
        "</channel></rss>"
    )

    def handler(request):
        if request.url.host == "arxiv.org":
            return httpx.Response(200, text=_rich_new_page())
        if request.url.host == "export.arxiv.org":
            return httpx.Response(403)
        if request.url.host == "oaipmh.arxiv.org":
            return httpx.Response(503)
        assert request.url.host == "rss.arxiv.org"
        return httpx.Response(200, text=rss)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        papers = fetch_papers(config.arxiv, client)
    by_id = {p.id: p for p in papers}
    assert by_id["2612.00082"].abstract == "Code at https://example.org/walk ."
    assert by_id["2612.00082"].version == "v1"
    assert by_id["2406.08946"].tracking_id == "2406.08946@v2"
    assert by_id["2406.08946"].published == "2026-12-02"


def test_fetch_by_ids_direct_falls_back_to_oai_with_structured_authors_and_version_check(config):
    structured = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/">'
        '<GetRecord><record><metadata><arXiv xmlns="http://arxiv.org/OAI/arXiv/">'
        "<id>2406.08946</id><authors><author><keyname>Lee</keyname><forenames>Bob</forenames>"
        "</author></authors></arXiv></metadata></record></GetRecord></OAI-PMH>"
    )
    raw = _oai_raw_xml(
        [
            (
                "2406.08946",
                "Dual Carrying",
                "Abstract text.",
                "cs.RO",
                [
                    ("v1", "Thu, 13 Jun 2024 09:17:10 GMT"),
                    ("v2", "Mon, 30 Nov 2026 13:30:25 GMT"),
                ],
                "B. Lee (Example Univ)",
            )
        ]
    ).replace("ListRecords", "GetRecord")

    def handler(request):
        if request.url.host == "export.arxiv.org":
            return httpx.Response(403)
        if request.url.params.get("metadataPrefix") == "arXiv":
            return httpx.Response(200, text=structured)
        return httpx.Response(200, text=raw)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        papers = fetch_by_ids(config.arxiv, client, ["2406.08946v2"])
        assert papers[0].authors == ["Bob Lee"]
        assert papers[0].version == "v2"
        with pytest.raises(ServiceError, match="version does not match"):
            fetch_by_ids(config.arxiv, client, ["2406.08946v1"])


def test_parse_new_page_entries_restores_this_https_url_anchors():
    entries = parse_new_page_entries(_rich_new_page())
    assert "https://example.org/walk" in entries["2612.00082"]["abstract"]
    assert "this https URL" not in entries["2612.00082"]["abstract"]


def test_arxiv_api_integrity_errors_never_trigger_oai_fallback(config):
    def handler(request):
        if request.url.host == "export.arxiv.org":
            return httpx.Response(200, text="<feed")
        pytest.fail(f"Unexpected fallback call to {request.url.host}")

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(ServiceError, match="malformed XML"):
            fetch_by_ids(config.arxiv, client, ["2610.00001"])


def test_api_window_falls_back_to_oai_pmh_on_403_and_filters_by_published_window(config):
    from datetime import UTC, datetime

    config.arxiv.source = "api"
    config.arxiv.categories = ["cs.RO"]
    config.arxiv.lookback_days = 7
    now = datetime(2026, 12, 2, 12, 0, tzinfo=UTC)

    def handler(request):
        if request.url.host == "export.arxiv.org":
            return httpx.Response(403, text="Forbidden")
        if request.url.host == "oaipmh.arxiv.org":
            if request.url.params.get("metadataPrefix") == "arXiv":
                return httpx.Response(
                    200,
                    text=(
                        '<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/">'
                        "<ListRecords>"
                        '<record><metadata><arXiv xmlns="http://arxiv.org/OAI/arXiv/">'
                        "<id>2612.00082</id>"
                        "<authors><author><keyname>Smith</keyname><forenames>Alice</forenames>"
                        "</author></authors>"
                        "</arXiv></metadata></record>"
                        "</ListRecords></OAI-PMH>"
                    ),
                )
            return httpx.Response(
                200,
                text=_oai_raw_xml(
                    [
                        (
                            "2612.00082",
                            "Compliant Walking",
                            "Project at https://example.org/walk",
                            "cs.RO",
                            [("v1", "Mon, 30 Nov 2026 10:00:00 GMT")],
                            "Alice Smith",
                        ),
                        (
                            "2406.08946",
                            "Older Revision",
                            "Older abstract",
                            "cs.RO",
                            [
                                ("v1", "Thu, 13 Jun 2024 08:00:00 GMT"),
                                ("v2", "Mon, 30 Nov 2026 11:00:00 GMT"),
                            ],
                            "Bob Jones",
                        ),
                    ]
                ),
            )
        pytest.fail(f"Unexpected host: {request.url.host}")

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        papers = fetch_papers(config.arxiv, client, now=now)
    # 2612.00082 (published 2026-11-30) is in window; 2406.08946 (2024-06-13) is filtered out.
    assert [p.id for p in papers] == ["2612.00082"]
    assert papers[0].authors == ["Alice Smith"]
    assert "https://example.org/walk" in papers[0].abstract
