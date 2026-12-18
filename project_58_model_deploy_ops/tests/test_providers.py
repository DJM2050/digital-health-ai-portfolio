import json
import httpx
import pytest
from project_58_model_deploy_ops.providers import LocalOpenAICompatibleProvider

def test_local_openai_compatible_adapter_parses_grounded_json():
    def handler(request):
        assert request.url.path=="/v1/chat/completions"
        assert request.headers["Authorization"]=="Bearer test-key"
        return httpx.Response(200,json={"choices":[{"message":{"content":json.dumps(
            {"text":"General source-based information.","citation_ids":["kb-1"]})}}]})
    provider=LocalOpenAICompatibleProvider("http://127.0.0.1:8000","local-model",
        api_key="test-key",transport=httpx.MockTransport(handler))
    result=provider.generate("summarize", [{"source_id":"kb-1","text":"Approved text"}],"en")
    assert result["citation_ids"]==["kb-1"]

def test_remote_plain_http_is_rejected():
    with pytest.raises(ValueError,match="HTTPS"):
        LocalOpenAICompatibleProvider("http://model.example.com","model")

def test_invalid_model_envelope_is_rejected():
    def handler(request):
        return httpx.Response(200,json={"choices":[{"message":{"content":"not json"}}]})
    provider=LocalOpenAICompatibleProvider("http://localhost:8000","model",transport=httpx.MockTransport(handler))
    with pytest.raises(RuntimeError,match="invalid response"):
        provider.generate("q",[{"source_id":"s","text":"t"}],"en")
