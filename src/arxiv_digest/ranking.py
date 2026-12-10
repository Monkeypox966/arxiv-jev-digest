"""Deterministic, user-editable affiliation preference; never an inferred quality verdict."""

from __future__ import annotations

import re
import unicodedata
from functools import lru_cache

from .config import RankingSettings
from .models import InstitutionAssessment, InstitutionMatch, Paper, PaperDetails, Ranking

_BROKEN_UMLAUT = re.compile(r"(?<=[A-Za-z])\s*[¨\u00a8]\s*([aouäöü])", re.I)
_MULTI_HYPHEN = re.compile(r"-{2,}")
_SPACED_AMP = re.compile(r"\s+&\s+")
_LEADING_BY = re.compile(r"^by\s+(?=\S)", re.I)
_PUNCT_FOLD = str.maketrans({"’": "'", "‘": "'", "ʼ": "'", "–": "-", "—": "-", "−": "-"})
_COUNTRY_SUFFIXES = frozenset(
    {
        "usa",
        "u.s.a.",
        "u.s.a",
        "us",
        "u.s.",
        "u.s",
        "united states",
        "united states of america",
        "uk",
        "u.k.",
        "u.k",
        "united kingdom",
        "great britain",
        "england",
        "scotland",
        "wales",
        "china",
        "p.r. china",
        "pr china",
        "p.r.china",
        "people's republic of china",
        "prc",
        "vietnam",
        "viet nam",
        "austria",
        "germany",
        "deutschland",
        "switzerland",
        "schweiz",
        "suisse",
        "france",
        "italy",
        "italia",
        "spain",
        "espana",
        "portugal",
        "netherlands",
        "the netherlands",
        "belgium",
        "luxembourg",
        "sweden",
        "norway",
        "denmark",
        "finland",
        "ireland",
        "iceland",
        "poland",
        "czech republic",
        "czechia",
        "hungary",
        "romania",
        "greece",
        "russia",
        "russian federation",
        "turkey",
        "turkiye",
        "israel",
        "japan",
        "korea",
        "south korea",
        "republic of korea",
        "taiwan",
        "india",
        "singapore",
        "hong kong",
        "hong kong sar",
        "macau",
        "macao",
        "canada",
        "australia",
        "new zealand",
        "brazil",
        "mexico",
        "chile",
        "argentina",
        "colombia",
        "saudi arabia",
        "uae",
        "united arab emirates",
        "qatar",
        "thailand",
        "malaysia",
        "indonesia",
        "philippines",
        "pakistan",
        "egypt",
        "south africa",
        "中国",
        "美国",
        "英国",
        "德国",
        "法国",
        "意大利",
        "瑞士",
        "日本",
        "韩国",
        "加拿大",
        "澳大利亚",
        "新加坡",
        "越南",
        "奥地利",
        "荷兰",
        "西班牙",
        "葡萄牙",
        "瑞典",
        "挪威",
        "丹麦",
        "芬兰",
        "波兰",
        "印度",
        "以色列",
    }
)


def normalize(value: str) -> str:
    text = _BROKEN_UMLAUT.sub(r"\1", value)
    text = unicodedata.normalize("NFKC", text).translate(_PUNCT_FOLD)
    text = _MULTI_HYPHEN.sub("-", text)
    text = _SPACED_AMP.sub(" and ", text)
    out: list[str] = []
    last_latin = False
    for ch in unicodedata.normalize("NFKD", text):
        if unicodedata.category(ch) == "Mn":
            if not last_latin:
                out.append(ch)
            continue
        out.append(ch)
        last_latin = ch.isascii() and ch.isalpha()
    folded = unicodedata.normalize("NFC", "".join(out))
    return " ".join(folded.casefold().split())


@lru_cache(maxsize=4096)
def alias_pattern(alias: str) -> re.Pattern:
    alias = normalize(alias)
    # Bound ASCII abbreviations so MIT cannot match MITRE or Smith. Chinese
    # aliases can appear inside a longer Chinese affiliation without spaces.
    left = r"(?<![a-z0-9])" if alias[0].isascii() and alias[0].isalnum() else ""
    right = r"(?![a-z0-9])" if alias[-1].isascii() and alias[-1].isalnum() else ""
    return re.compile(left + re.escape(alias) + right)


def matches_alias(institution: str, alias: str) -> bool:
    return bool(alias_pattern(alias).search(normalize(institution)))


def clean_affiliation_query(value: str) -> str:
    """Strip non-identifying leading 'By ' and trailing comma-separated country tokens."""
    text = _LEADING_BY.sub("", value.strip()).strip()
    parts = [part.strip() for part in text.split(",")]
    while len(parts) > 1 and (not parts[-1] or normalize(parts[-1]) in _COUNTRY_SUFFIXES):
        parts.pop()
    cleaned = ", ".join(parts).strip()
    return cleaned or value.strip()


def strip_affiliation_noise(value: str) -> str:
    """Normalized lookup/dedup key free of leading 'By ' and trailing country suffixes."""
    return normalize(clean_affiliation_query(value))


def company_identity(text: str) -> str:
    """Accept legal suffixes/known locations, never arbitrary research-unit suffixes."""
    parts = [part.strip() for part in text.split(",")]
    legal = r"(?:incorporated|inc|limited|ltd|llc|corporation|corp|co|gmbh|ag|s\.a|pte|plc)\.?"
    locations = _COUNTRY_SUFFIXES | {
        "san francisco",
        "mountain view",
        "menlo park",
        "palo alto",
        "cupertino",
        "seattle",
        "boston",
        "pittsburgh",
        "new york",
        "austin",
        "london",
        "california",
        "ca",
        "beijing",
        "shanghai",
        "shenzhen",
        "hangzhou",
        "suzhou",
        "wuxi",
        "munich",
        "zurich",
        "paris",
        "genoa",
        "tokyo",
        "seoul",
        "toronto",
        "montreal",
        "北京",
        "上海",
        "深圳",
        "杭州",
    }
    while len(parts) > 1 and (
        parts[-1] in locations
        or re.fullmatch(legal, parts[-1])
        or re.fullmatch(r"(?:co\.?\s*,?\s*ltd\.?|pte\.?\s*ltd\.?)", parts[-1])
    ):
        parts.pop()
    result = ",".join(parts).strip()
    return re.sub(
        r"(?:\s+(?:co\.?\s*,?\s*ltd\.?|pte\.?\s*ltd\.?|" + legal + r"))+$", "", result
    ).strip()


def passes_institution_filter(ranking: Ranking, settings: RankingSettings) -> bool:
    if not settings.enabled:
        return True
    if ranking.status == "unknown":
        return settings.unknown_policy == "keep"
    if ranking.status == "unlisted":
        return settings.unlisted_policy == "keep"
    if ranking.institution_score >= settings.min_institution_score:
        return True
    if (
        settings.high_relevance_bypass is not None
        and ranking.relevance_score >= settings.high_relevance_bypass
        and ranking.institution_score >= min(settings.neutral_score, 0.6)
    ):
        return True
    return False


def manual_matches(institution: str, settings: RankingSettings) -> list[InstitutionMatch]:
    matches, spans = [], []
    text = normalize(institution)
    # A parenthesized abbreviation belongs to the preceding full institution.
    # Never let NTU in 'National Taiwan University (NTU)' identify Nanyang.
    definitions = []
    for group in re.finditer(r"\(([a-z0-9&-]{2,10})\)", text):
        prefix = re.split(r"[;|]", text[: group.start()])[-1].strip()
        expanded = [
            (rule.name, len(normalize(alias)))
            for rule in settings.institutions
            for alias in rule.aliases
            if len(normalize(alias)) > 10 and matches_alias(prefix, alias)
        ]
        if expanded:
            longest = max(length for _, length in expanded)
            owners = {name for name, length in expanded if length == longest}
            definitions.append((group.start(1), group.end(1), owners))
        elif re.search(r"university|institute|college|academy|大学|学院|研究[所院]", prefix):
            definitions.append((group.start(1), group.end(1), set()))
    for rule in settings.institutions:
        found = []
        for alias in rule.aliases:
            if rule.match_mode == "exact" and company_identity(text) != company_identity(
                normalize(alias)
            ):
                continue
            occurrences = [
                occurrence
                for occurrence in alias_pattern(alias).finditer(text)
                if not any(
                    start <= occurrence.start()
                    and occurrence.end() <= end
                    and rule.name not in owners
                    for start, end, owners in definitions
                )
            ]
            if occurrences:
                found.append((alias, occurrences))
        if not found:
            continue
        alias = max((value for value, _ in found), key=lambda value: len(normalize(value)))
        matches.append(
            InstitutionMatch(institution=institution, rule=rule.name, alias=alias, score=rule.score)
        )
        spans.append([span for _, occurrences in found for span in occurrences])
    # A qualified campus/institute overrides the parent name nested inside it.
    # Distinct, non-overlapping institutions can still contribute independently.
    return [
        item
        for index, item in enumerate(matches)
        if any(
            not any(
                other.start() <= span.start()
                and span.end() <= other.end()
                and other.end() - other.start() > span.end() - span.start()
                for other_index, other_spans in enumerate(spans)
                if other_index != index
                for other in other_spans
            )
            for span in spans[index]
        )
    ]


def rank_paper(
    paper: Paper,
    relevance: float,
    details: PaperDetails | None,
    settings: RankingSettings,
    *,
    assessments: dict[str, InstitutionAssessment] | None = None,
) -> Ranking:
    matches, evaluated, scores = [], [], []
    affiliations = details.verified_affiliations() if details else []
    for affiliation in affiliations:
        fixed = manual_matches(affiliation.institution, settings)
        if fixed:
            # Explicit user preferences always override any cached model opinion.
            matches.extend(fixed)
            scores.extend(match.score for match in fixed)
            continue
        lookup = strip_affiliation_noise(affiliation.institution)
        assessment = (assessments or {}).get(lookup)
        if assessment is None:
            assessment = (assessments or {}).get(normalize(affiliation.institution))
        if assessment is not None:
            evaluated.append(assessment)
            scores.append(assessment.score)
        else:
            scores.append(settings.neutral_score)
    matches.sort(key=lambda match: (-match.score, match.rule, match.institution))
    institution_score = max(scores, default=settings.neutral_score)
    weight = settings.institution_weight if settings.enabled else 0.0
    return Ranking(
        relevance_score=relevance,
        institution_score=institution_score,
        institution_weight=weight,
        score=(1 - weight) * relevance + weight * institution_score,
        status=(
            "matched"
            if matches or any(item.status == "rule" for item in evaluated)
            else "assessed"
            if any(item.status == "assessed" for item in evaluated)
            else "unlisted"
            if affiliations
            else "unknown"
        ),
        matches=matches,
        assessments=evaluated,
    )
