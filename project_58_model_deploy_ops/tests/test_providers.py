import json

import httpx
import pytest

from project_58_model_deploy_ops.providers import LocalOpenAICompatibleProvider


def provider_for(payload):
    def handler(request):
        assert request.url.path == "/v1/chat/completions"
        return httpx.Response(200, json={"choices": [{"message": {"content": json.dumps(payload)}}]})
    return LocalOpenAICompatibleProvider(
        "http://127.0.0.1:8000", "local-model",
        api_key="test-key", transport=httpx.MockTransport(handler),
    )


def test_local_openai_compatible_adapter_parses_grounded_json():
    provider = provider_for({
        "text": "General source-based information.",
        "citation_ids": ["kb-1"],
    })
    result = provider.generate(
        "summarize", [{"source_id": "kb-1", "text": "Approved text"}], "en"
    )
    assert result["citation_ids"] == ["kb-1"]


def test_remote_plain_http_is_rejected():
    with pytest.raises(ValueError, match="HTTPS"):
        LocalOpenAICompatibleProvider("http://model.example.com", "model")


@pytest.mark.parametrize("url", [
    "https://user:password@model.example.com",
    "https://model.example.com/path?token=secret",
    "https://model.example.com/path#fragment",
])
def test_endpoint_url_rejects_embedded_credentials_and_parameters(url):
    with pytest.raises(ValueError, match="credentials"):
        LocalOpenAICompatibleProvider(url, "model")


def test_invalid_model_envelope_is_rejected():
    def handler(request):
        return httpx.Response(200, json={"choices": [{"message": {"content": "not json"}}]})
    provider = LocalOpenAICompatibleProvider(
        "http://localhost:8000", "model", transport=httpx.MockTransport(handler)
    )
    with pytest.raises(RuntimeError, match="invalid response"):
        provider.generate("q", [{"source_id": "s", "text": "t"}], "en")


def test_unknown_citation_is_rejected():
    provider = provider_for({"text": "Unsupported answer", "citation_ids": ["not-in-context"]})
    with pytest.raises(RuntimeError, match="not present"):
        provider.generate("q", [{"source_id": "s", "text": "t"}], "en")


def test_duplicate_citations_are_rejected():
    provider = provider_for({"text": "Answer", "citation_ids": ["s", "s"]})
    with pytest.raises(RuntimeError, match="duplicates"):
        provider.generate("q", [{"source_id": "s", "text": "t"}], "en")


def test_empty_abstention_cannot_claim_citations():
    provider = provider_for({"text": "", "citation_ids": ["s"]})
    with pytest.raises(RuntimeError, match="empty abstention"):
        provider.generate("q", [{"source_id": "s", "text": "t"}], "en")


def test_invalid_and_duplicate_documents_are_rejected():
    provider = provider_for({"text": "Answer", "citation_ids": []})
    with pytest.raises(ValueError, match="non-empty"):
        provider.generate(" ", [{"source_id": "s", "text": "t"}], "en")
    with pytest.raises(ValueError, match="duplicate source_id"):
        provider.generate("q", [
            {"source_id": "s", "text": "one"},
            {"source_id": "s", "text": "two"},
        ], "en")



def test_non_empty_answer_requires_a_retrieved_source_citation():
    provider = provider_for({"text": "Uncited answer", "citation_ids": []})
    with pytest.raises(RuntimeError, match="requires at least one"):
        provider.generate("q", [{"source_id": "s", "text": "t"}], "en")


def test_response_rejects_unexpected_fields():
    provider = provider_for({
        "text": "Answer", "citation_ids": ["s"], "debug": "unexpected"
    })
    with pytest.raises(RuntimeError, match="exactly text and citation_ids"):
        provider.generate("q", [{"source_id": "s", "text": "t"}], "en")
