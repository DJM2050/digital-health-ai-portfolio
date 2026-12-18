"""Bounded WebSocket audio transport for the Project 55 voice pipeline."""
from __future__ import annotations
import hmac
import os
from fastapi import FastAPI,WebSocket,WebSocketDisconnect
from .pipeline import ASRProvider,TextProvider,TTSProvider,run_turn

class UnconfiguredASR:
    async def transcribe(self,audio_chunks,language):
        raise RuntimeError("ASR provider is not configured")
class UnconfiguredText:
    async def generate(self,text,evidence_ids):
        raise RuntimeError("text provider is not configured")
class UnconfiguredTTS:
    async def synthesize(self,text,language):
        if False:yield b""
        raise RuntimeError("TTS provider is not configured")

def create_app(asr:ASRProvider|None=None,text_model:TextProvider|None=None,
    tts:TTSProvider|None=None,auth_token:str|None=None,max_chunks:int=128,
    max_audio_bytes:int=5*1024*1024,timeout_seconds:float=20.0):
    app=FastAPI(title="Project 55 — Voice Pipeline Gateway",version="0.2.0")
    app.state.asr=asr or UnconfiguredASR()
    app.state.text_model=text_model or UnconfiguredText()
    app.state.tts=tts or UnconfiguredTTS()
    app.state.auth_token=auth_token if auth_token is not None else os.getenv("PROJECT55_DEMO_TOKEN")
    app.state.max_chunks=max_chunks;app.state.max_audio_bytes=max_audio_bytes
    app.state.timeout_seconds=timeout_seconds

    @app.get("/health/live")
    def live():
        return {"status":"ok","transport":"websocket","data_mode":"synthetic-only",
            "auth_configured":bool(app.state.auth_token),"full_duplex_streaming":False}

    @app.websocket("/v1/voice/session")
    async def voice_session(websocket:WebSocket):
        await websocket.accept()
        if not app.state.auth_token:
            await websocket.send_json({"event":"blocked","reason":"demo_auth_not_configured"})
            await websocket.close(code=1013);return
        try:
            start=await websocket.receive_json()
        except (WebSocketDisconnect,ValueError):
            await websocket.close(code=1002);return
        if not isinstance(start,dict) or start.get("event")!="start":
            await websocket.send_json({"event":"blocked","reason":"start_event_required"})
            await websocket.close(code=1002);return
        supplied=start.get("token")
        if not isinstance(supplied,str) or not hmac.compare_digest(supplied,app.state.auth_token):
            await websocket.send_json({"event":"blocked","reason":"invalid_demo_token"})
            await websocket.close(code=1008);return
        language=start.get("language")
        consent=start.get("consent_confirmed") is True
        if language not in {"en","am","om"}:
            await websocket.send_json({"event":"blocked","reason":"unsupported_language"})
            await websocket.close(code=1008);return
        if not consent:
            await websocket.send_json({"event":"blocked","reason":"recording_or_processing_consent_required"})
            await websocket.close(code=1008);return

        audio_chunks=[];total_bytes=0
        try:
            while True:
                message=await websocket.receive()
                if message["type"]=="websocket.disconnect":
                    return
                if message.get("bytes") is not None:
                    chunk=message["bytes"]
                    total_bytes+=len(chunk)
                    if not chunk or len(audio_chunks)+1>app.state.max_chunks or total_bytes>app.state.max_audio_bytes:
                        await websocket.send_json({"event":"blocked","reason":"audio_session_limit_exceeded"})
                        await websocket.close(code=1009);return
                    audio_chunks.append(chunk)
                    await websocket.send_json({"event":"audio_chunk_received","chunks":len(audio_chunks),"bytes_received":total_bytes})
                    continue
                text=message.get("text")
                if text:
                    import json
                    try:event=json.loads(text)
                    except json.JSONDecodeError:
                        await websocket.send_json({"event":"blocked","reason":"invalid_control_message"})
                        await websocket.close(code=1002);return
                    if event.get("event")=="cancel":
                        await websocket.send_json({"event":"cancelled"})
                        await websocket.close(code=1000);return
                    if event.get("event")=="audio_end":
                        break
                    await websocket.send_json({"event":"blocked","reason":"unknown_control_event"})
                    await websocket.close(code=1002);return
            if not audio_chunks:
                await websocket.send_json({"event":"blocked","reason":"audio_chunks_required"})
                await websocket.close(code=1008);return
            async for result in run_turn(audio_chunks,language,consent,app.state.asr,
                    app.state.text_model,app.state.tts,start.get("evidence_ids",[]),
                    timeout_seconds=app.state.timeout_seconds):
                if result.event=="audio_frame":
                    await websocket.send_bytes(result.payload["audio"])
                else:
                    await websocket.send_json({"event":result.event,**result.payload})
            await websocket.close(code=1000)
        except WebSocketDisconnect:
            return
    return app

app=create_app()
