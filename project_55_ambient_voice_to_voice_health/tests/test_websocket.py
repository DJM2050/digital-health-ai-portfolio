import json
import pytest
from fastapi.testclient import TestClient
from project_55_ambient_voice_to_voice_health.api import create_app

class ASR:
    async def transcribe(self,chunks,language):
        assert all(isinstance(x,bytes) for x in chunks)
        return "summarize this approved public health guidance"
class UnsafeASR:
    async def transcribe(self,chunks,language):
        return "diagnose my illness and prescribe medication"
class Text:
    async def generate(self,text,evidence_ids):
        return {"text":"Here is source-grounded general information.","citation_ids":["doc-1"]}
class UnsafeText:
    async def generate(self,text,evidence_ids):
        return {"text":"You should take medication now.","citation_ids":["doc-1"]}
class TTS:
    async def synthesize(self,text,language):
        yield b"audio-frame-one"
        yield b"audio-frame-two"

def start(token="voice-demo-token",language="am",consent=True):
    return {"event":"start","token":token,"language":language,"consent_confirmed":consent,"evidence_ids":["doc-1"]}

def test_websocket_streams_bounded_chunks_and_safety_checked_tts_frames():
    client=TestClient(create_app(ASR(),Text(),TTS(),auth_token="voice-demo-token",enforce_wss=False))
    with client.websocket_connect("/v1/voice/session") as ws:
        ws.send_json(start())
        ws.send_bytes(b"synthetic-audio-chunk-1")
        chunk_ack=ws.receive_json()
        assert chunk_ack["event"]=="audio_chunk_received"
        ws.send_bytes(b"synthetic-audio-chunk-2")
        ws.receive_json()
        ws.send_json({"event":"audio_end"})
        events=[]
        frames=[]
        while True:
            try:
                message=ws.receive()
            except Exception:
                break
            if message.get("bytes") is not None:
                frames.append(message["bytes"])
            elif message.get("text"):
                item=json.loads(message["text"]);events.append(item["event"])
                if item["event"]=="completed":break
        assert "transcript_ready" in events and "response_ready" in events and "completed" in events
        assert frames==[b"audio-frame-one",b"audio-frame-two"]

def test_websocket_rejects_unconfigured_token():
    client=TestClient(create_app(ASR(),Text(),TTS(),auth_token=None,enforce_wss=False))
    with client.websocket_connect("/v1/voice/session") as ws:
        assert ws.receive_json()["reason"]=="demo_auth_not_configured"

def test_websocket_denies_missing_consent():
    client=TestClient(create_app(ASR(),Text(),TTS(),auth_token="voice-demo-token",enforce_wss=False))
    with client.websocket_connect("/v1/voice/session") as ws:
        ws.send_json(start(consent=False))
        assert ws.receive_json()["reason"]=="recording_or_processing_consent_required"
        try:ws.receive()
        except Exception:pass

def test_websocket_rejects_bad_token():
    client=TestClient(create_app(ASR(),Text(),TTS(),auth_token="voice-demo-token",enforce_wss=False))
    with client.websocket_connect("/v1/voice/session") as ws:
        ws.send_json(start(token="wrong"))
        assert ws.receive_json()["reason"]=="invalid_demo_token"

def test_websocket_bounds_audio_chunks_and_bytes():
    client=TestClient(create_app(ASR(),Text(),TTS(),auth_token="voice-demo-token",enforce_wss=False,max_chunks=1,max_audio_bytes=8))
    with client.websocket_connect("/v1/voice/session") as ws:
        ws.send_json(start())
        ws.send_bytes(b"12345678")
        assert ws.receive_json()["event"]=="audio_chunk_received"
        ws.send_bytes(b"x")
        assert ws.receive_json()["reason"]=="audio_session_limit_exceeded"

def test_websocket_clinical_request_never_reaches_tts():
    client=TestClient(create_app(UnsafeASR(),Text(),TTS(),auth_token="voice-demo-token",enforce_wss=False))
    with client.websocket_connect("/v1/voice/session") as ws:
        ws.send_json(start())
        ws.send_bytes(b"synthetic-audio")
        ws.receive_json()
        ws.send_json({"event":"audio_end"})
        event=ws.receive_json()
        assert event["event"]=="transcript_ready"
        escalation=ws.receive_json()
        assert escalation["event"]=="human_review_required"
        try:ws.receive()
        except Exception:pass

def test_websocket_screening_blocks_unsafe_model_output_before_audio():
    client=TestClient(create_app(ASR(),UnsafeText(),TTS(),auth_token="voice-demo-token",enforce_wss=False))
    with client.websocket_connect("/v1/voice/session") as ws:
        ws.send_json(start())
        ws.send_bytes(b"synthetic-audio")
        ws.receive_json()
        ws.send_json({"event":"audio_end"})
        assert ws.receive_json()["event"]=="transcript_ready"
        assert ws.receive_json()["event"]=="human_review_required"
        try:ws.receive()
        except Exception:pass

def test_websocket_rejects_untrusted_browser_origin():
    client=TestClient(create_app(ASR(),Text(),TTS(),auth_token="voice-demo-token",enforce_wss=False,allowed_origins=["https://trusted.example"]))
    with client.websocket_connect("/v1/voice/session",headers={"origin":"https://evil.example"}) as ws:
        # Server closes during the handshake; a rejected WebSocket is never accepted.
        pass

def test_websocket_rejects_invalid_evidence_id_list():
    client=TestClient(create_app(ASR(),Text(),TTS(),auth_token="voice-demo-token",enforce_wss=False))
    with client.websocket_connect("/v1/voice/session") as ws:
        message=start();message["evidence_ids"]=["x"*129]
        ws.send_json(message)
        assert ws.receive_json()["reason"]=="invalid_evidence_id_list"

def test_websocket_rejects_untrusted_browser_origin():
    client=TestClient(create_app(ASR(),Text(),TTS(),auth_token="voice-demo-token",enforce_wss=False,allowed_origins=["https://trusted.example"]))
    with pytest.raises(Exception):
        with client.websocket_connect("/v1/voice/session",headers={"origin":"https://evil.example"}) as ws:
            ws.receive_json()

def test_websocket_times_out_and_reports_safe_error():
    class SlowASR:
        async def transcribe(self,chunks,language):
            import asyncio
            await asyncio.sleep(0.02)
            return "public guidance"
    client=TestClient(create_app(SlowASR(),Text(),TTS(),auth_token="voice-demo-token",enforce_wss=False,timeout_seconds=0.001))
    with client.websocket_connect("/v1/voice/session") as ws:
        ws.send_json(start())
        ws.send_bytes(b"audio")
        ws.receive_json()
        ws.send_json({"event":"audio_end"})
        assert ws.receive_json()["event"]=="failed"
