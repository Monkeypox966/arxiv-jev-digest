import json

import httpx
import pytest
from conftest import jev_response

from arxiv_digest.clients import (
    DeepSeekClient,
    JevClient,
    output_problem,
    parse_decision,
    repair_json_object,
    summary_key,
)
from arxiv_digest.http import ServiceError
from arxiv_digest.models import COMPACT_AUXILIARY_NOTE, InstitutionIdentity, Summary
from arxiv_digest.usage import UsageTracker


@pytest.mark.parametrize("value", [True, "0.9", None, float("nan"), float("inf"), -0.01, 1.1])
def test_invalid_probabilities(config, value):
    data = jev_response(config)
    data["answers"]["interest_agents"]["noul"] = value
    with pytest.raises(ServiceError):
        parse_decision(data, config)


def test_missing_answer_never_becomes_zero(config):
    data = jev_response(config)
    del data["answers"]["interest_agents"]
    with pytest.raises(ServiceError):
        parse_decision(data, config)


def test_weighted_scoring_and_exclusion(config):
    data = jev_response(config, interest=0.8, exclusion=0.9)
    decision = parse_decision(data, config)
    assert decision.score == pytest.approx(0.8)
    assert decision.excluded
    config.selection.combine = "noisy_or"
    assert parse_decision(data, config).score == pytest.approx(1 - 0.2 * 0.28 * 0.28)


def test_jev_wire_format_and_no_author_bias(config, paper):
    captured = []

    def handler(request):
        captured.append(json.loads(request.content))
        return httpx.Response(200, json=jev_response(config))

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        JevClient(config, client).judge(paper)
    body = captured[0]
    assert "authors" not in body["state"]
    assert len(body["questions"]) == len(config.interests) + len(config.exclusions)
    assert body["questions"]["interest_agents"]["type"] == "noul"


@pytest.mark.parametrize("status,expected_calls", [(401, 1), (402, 1), (429, 3), (503, 3)])
def test_jev_retry_policy(config, paper, status, expected_calls):
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(status, json={"secret": "must not appear in error"})

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(ServiceError) as error:
            JevClient(config, client).judge(paper)
    assert len(calls) == expected_calls
    assert "must not appear" not in str(error.value)


@pytest.mark.parametrize(
    "first", ["invalid_json", "empty", "truncated", "503", "malformed_finish_reason"]
)
def test_summary_retries_incomplete_or_transient(config, paper, summary, first):
    calls = []

    def handler(request):
        calls.append(json.loads(request.content))
        if len(calls) == 1:
            if first == "503":
                return httpx.Response(503)
            content = "" if first == "empty" else "not-json"
            reason = "length" if first == "truncated" else "stop"
            if first == "malformed_finish_reason":
                reason = {"unexpected": "format"}
            return httpx.Response(
                200,
                json={
                    "choices": [
                        {
                            "finish_reason": reason,
                            "message": {"content": content},
                        }
                    ]
                },
            )
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": summary.model_dump_json()},
                    }
                ]
            },
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        result = DeepSeekClient(config, client).summarize(paper)
    assert result == summary
    assert len(calls) == 2
    assert calls[0]["response_format"] == {"type": "json_object"}
    assert calls[0]["thinking"] == {"type": "disabled"}


def test_summary_fatal_auth_does_not_retry(config, paper):
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(401)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(ServiceError):
            DeepSeekClient(config, client).summarize(paper)
    assert len(calls) == 1


def test_summary_cache_invalidates_on_language_or_content(config, paper, monkeypatch):
    key = summary_key(config, paper)
    with monkeypatch.context() as previous:
        previous.setattr("arxiv_digest.clients.SUMMARY_PROMPT_VERSION", 5)
        assert summary_key(config, paper) != key
    config.deepseek.language = "English"
    assert summary_key(config, paper) != key


@pytest.mark.parametrize(
    "change,field,error_type",
    [
        ({"method": ["step one"]}, "method", "string_type"),
        ({"limitations": None}, "limitations", "string_type"),
        ({"tldr": " "}, "tldr", "string_too_short"),
    ],
)
def test_summary_retry_explains_schema_failure_without_changing_source(
    config, paper, summary, change, field, error_type
):
    calls = []

    def handler(request):
        body = json.loads(request.content)
        calls.append(body)
        value = summary.model_dump()
        if len(calls) == 1:
            value.update(change)
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": json.dumps(value)},
                    }
                ]
            },
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        assert DeepSeekClient(config, client).summarize(paper) == summary
    assert len(calls) == 2
    correction = calls[1]["messages"][0]["content"]
    assert error_type in correction and field in correction
    assert "Required JSON schema" in correction
    assert calls[1]["messages"][1] == calls[0]["messages"][1]
    assert calls[1]["max_tokens"] == calls[0]["max_tokens"] == config.deepseek.max_tokens


def test_summary_failure_is_bounded_and_diagnostics_do_not_leak_model_values(
    config, paper, summary, caplog
):
    calls = []
    secret = "untrusted-response-value-must-not-be-logged"
    bad = {**summary.model_dump(), secret: secret, "method": [secret]}

    def handler(request):
        calls.append(json.loads(request.content))
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": json.dumps(bad)},
                    }
                ]
            },
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(ServiceError, match="schema_validation") as error:
            DeepSeekClient(config, client).summarize(paper)
    assert len(calls) == config.deepseek.attempts
    assert paper.id in str(error.value) and paper.id in caplog.text
    assert "string_type" in caplog.text and "method" in caplog.text
    assert secret not in caplog.text and secret not in str(error.value)
    assert secret not in json.dumps(calls)


def test_truncated_even_parseable_translation_is_regenerated_without_abridging(
    config, paper, summary
):
    calls = []

    def handler(request):
        calls.append(json.loads(request.content))
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "length" if len(calls) == 1 else "stop",
                        "message": {"content": summary.model_dump_json()},
                    }
                ]
            },
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        assert DeepSeekClient(config, client).summarize(paper) == summary
    assert len(calls) == 2
    assert "unfinished_completion" in calls[1]["messages"][0]["content"]
    assert "never shorten or omit source content" in calls[1]["messages"][0]["content"]
    assert "compact enough" not in calls[1]["messages"][0]["content"]


def test_full_translation_exceeds_old_character_cap_without_truncation(config, paper, summary):
    translation = (
        "完整翻译原文中的研究内容、实验数据与限定条件。" * 80
    ) + "\n\n最后一句保留 https://example.org 和 42%。"
    value = {**summary.model_dump(), "tldr": translation}
    calls = []

    def handler(request):
        calls.append(json.loads(request.content))
        return httpx.Response(
            200,
            json={
                "choices": [{"finish_reason": "stop", "message": {"content": json.dumps(value)}}]
            },
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        result = DeepSeekClient(config, client).summarize(paper)
    assert len(translation) > 1200
    assert result.tldr == translation
    assert json.loads(calls[0]["messages"][1]["content"]) == {
        "title": paper.title,
        "abstract": paper.abstract,
    }
    assert "160-220" not in calls[0]["messages"][0]["content"]


@pytest.mark.parametrize(
    "raw,expected_tldr",
    [
        (
            '```json\n{"title_zh": "标题", "tldr": "完整译文"}\n```',
            "完整译文",
        ),
        (
            'Here is the JSON:\n{"title_zh": "标题", '
            '"tldr": "公式 $\\alpha + \\mathcal{L} + \\underline{x}$"}\nDone.',
            r"公式 $\alpha + \mathcal{L} + \underline{x}$",
        ),
        (
            '{"title_zh": "标题", "tldr": "第一段\n第二段",}',
            "第一段\n第二段",
        ),
        (
            '{"title_zh": "标题", "tldr": "我们提出"双人搬运"框架，测试"椅子", 并报告结果。"}',
            '我们提出"双人搬运"框架，测试"椅子", 并报告结果。',
        ),
    ],
)
def test_repair_json_object_handles_fences_escapes_control_chars_and_inner_quotes(
    raw, expected_tldr
):
    repaired = repair_json_object(raw)
    data = json.loads(repaired)
    assert data["title_zh"] == "标题"
    assert data["tldr"] == expected_tldr


def test_repair_json_object_never_fabricates_for_non_json():
    assert repair_json_object("not-json-at-all") == "not-json-at-all"
    with pytest.raises(ValueError):
        json.loads(repair_json_object('{"title_zh": "truncated'))


def test_summary_rejects_invalid_control_characters(config, paper, summary):
    calls = []
    bad = {**summary.model_dump(), "tldr": "包含非法控制符 $\x08eta$"}

    def handler(request):
        calls.append(json.loads(request.content))
        payload = bad if len(calls) == 1 else summary.model_dump()
        return httpx.Response(
            200,
            json={
                "choices": [{"finish_reason": "stop", "message": {"content": json.dumps(payload)}}]
            },
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        assert DeepSeekClient(config, client).summarize(paper) == summary
    assert len(calls) == 2
    assert "value_error" in calls[1]["messages"][0]["content"]


def test_compact_summary_requires_only_title_and_tldr_and_invalidates_cache(config, paper):
    full_key = summary_key(config, paper)
    config.compact_summaries = True
    assert summary_key(config, paper) != full_key
    calls = []

    def handler(request):
        calls.append(json.loads(request.content))
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {
                            "content": json.dumps(
                                {"title_zh": "双人形协同搬运", "tldr": "完整忠实译文。"},
                                ensure_ascii=False,
                            )
                        },
                    }
                ]
            },
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        result = DeepSeekClient(config, client).summarize(paper)
    assert len(calls) == 1
    assert result.title_zh == "双人形协同搬运"
    assert result.tldr == "完整忠实译文。"
    assert result.problem == COMPACT_AUXILIARY_NOTE
    assert result.limitations == COMPACT_AUXILIARY_NOTE
    assert "problem" not in calls[0]["messages"][0]["content"]


def test_fallback_model_escalates_on_final_retry_and_tracks_usage(config, paper, summary):
    config.deepseek.model = "deepseek-flash"
    config.deepseek.fallback_model = "deepseek-v4-pro"
    config.deepseek.attempts = 3
    models_seen = []
    usage = UsageTracker(config.budget)

    def handler(request):
        body = json.loads(request.content)
        models_seen.append(body["model"])
        content = summary.model_dump_json() if body["model"] == "deepseek-v4-pro" else "bad-json"
        return httpx.Response(
            200,
            json={
                "choices": [{"finish_reason": "stop", "message": {"content": content}}],
                "usage": {"prompt_tokens": 100, "completion_tokens": 50},
            },
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        result = DeepSeekClient(config, client, usage=usage).summarize(paper)
    assert result == summary
    assert models_seen == ["deepseek-flash", "deepseek-flash", "deepseek-v4-pro"]
    assert usage.snapshot()["totals"]["deepseek_calls"] == 3


def test_output_problem_reports_purpose_fields_and_safe_json_detail():
    from pydantic import ValidationError

    with pytest.raises(ValidationError) as err:
        InstitutionIdentity.model_validate_json('{"confidence": "bad"}')
    problem = output_problem(
        err.value, "stop", allowed_fields=set(InstitutionIdentity.model_fields)
    )
    assert problem["issues"][0]["field"] == "confidence"

    with pytest.raises(ValidationError) as json_err:
        Summary.model_validate_json('{"title_zh": "secret-value-not-logged')
    json_problem = output_problem(json_err.value, "stop", allowed_fields=set(Summary.model_fields))
    assert json_problem["issues"][0]["type"] == "json_invalid"
    assert json_problem["issues"][0]["detail"] == "eof_or_unterminated"
    assert "secret-value-not-logged" not in json.dumps(json_problem)


def test_non_summary_purpose_receives_retry_correction_and_hashed_label(config, caplog):
    calls = []

    def handler(request):
        body = json.loads(request.content)
        calls.append(body)
        payload = (
            {"canonical_name": "Org", "website": "ftp://bad", "confidence": 0.9}
            if len(calls) == 1
            else {"canonical_name": "Org", "website": "https://org.example/", "confidence": 0.9}
        )
        return httpx.Response(
            200,
            json={
                "choices": [{"finish_reason": "stop", "message": {"content": json.dumps(payload)}}]
            },
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        result = DeepSeekClient(config, client).complete_json(
            "Identify org",
            {"institution": "Example Secret Org Name"},
            InstitutionIdentity.model_validate_json,
            purpose="institution_identity",
        )
    assert result.website == "https://org.example/"
    assert len(calls) == 2
    assert "Validation diagnostics" in calls[1]["messages"][0]["content"]
    assert "website" in calls[1]["messages"][0]["content"]
    assert "Example Secret Org Name" not in caplog.text
    assert "document=unspecified" not in caplog.text
