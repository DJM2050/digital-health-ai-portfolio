"""Bounded WebSocket audio transport for the Project 55 voice pipeline."""
from __future__ import annotations
import hmac
import ipaddress
import json
import os
import time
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
    max_audio_bytes:int=5*1024*1024,timeout_seconds:float=20.0,
    max_session_seconds:float=180.0,max_audio_frame_bytes:int=256*1024,
    allowed_origins:list[str]|None=None,enforce_wss:bool=True):
    if max_chunks<1 or max_audio_bytes<1 or max_audio_frame_bytes<1:
        raise ValueError("audio bounds must be positive")
    if timeout_seconds<=0 or max_session_seconds<=0:
        raise ValueError("timeout and session duration must be positive")
    app=FastAPI(title="Project 55 — Voice Pipeline Gateway",version="0.3.0")
    app.state.asr=asr or UnconfiguredASR()
    app.state.text_model=text_model or UnconfiguredText()
    app.state.tts=tts or UnconfiguredTTS()
    app.state.auth_token=auth_token if auth_token is not None else os.getenv("PROJECT55_DEMO_TOKEN")
    app.state.max_chunks=max_chunks;app.state.max_audio_bytes=max_audio_bytes
    app.state.max_audio_frame_bytes=max_audio_frame_bytes
    app.state.timeout_seconds=timeout_seconds;app.state.max_session_seconds=max_session_seconds
    app.state.allowed_origins=set(allowed_origins or [])
    app.state.enforce_wss=enforce_wss

    @app.get("/health/live")
    def live():
        return {"status":"ok","transport":"websocket","data_mode":"synthetic-only",
            "auth_configured":bool(app.state.auth_token),"full_duplex_streaming":False,
            "wss_required":app.state.enforce_wss,"origin_allowlist_configured":bool(app.state.allowed_origins)}

    @app.websocket("/v1/voice/session")
    async def voice_session(websocket:WebSocket):
        origin=websocket.headers.get("origin")
        if origin and origin not in app.state.allowed_origins:
            await websocket.close(code=1008);return
        if app.state.enforce_wss and websocket.scope.get("scheme")!="wss":
            host=websocket.client.host if websocket.client else ""
            try:is_loopback=ipaddress.ip_address(host).is_loopback
            except ValueError:is_loopback=False
            if not is_loopback:
                await websocket.close(code=1008);return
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
        evidence_ids=start.get("evidence_ids",[])
        if language not in {"en","am","om"}:
            await websocket.send_json({"event":"blocked","reason":"unsupported_language"})
            await websocket.close(code=1008);return
        if not consent:
            await websocket.send_json({"event":"blocked","reason":"recording_or_processing_consent_required"})
            await websocket.close(code=1008);return
        if not isinstance(evidence_ids,list) or len(evidence_ids)>20 or any(
            not isinstance(x,str) or not x.strip() or len(x)>128 for x in evidence_ids):
            await websocket.send_json({"event":"blocked","reason":"invalid_evidence_id_list"})
            await websocket.close(code=1008);return

        audio_chunks=[];total_bytes=0;session_started=time.monotonic()
        try:
            while True:
                remaining=app.state.max_session_seconds-(time.monotonic()-session_started)
                if remaining<=0:
                    await websocket.send_json({"event":"blocked","reason":"audio_session_timeout"})
                    await websocket.close(code=1008);return
                try:
                    message=await __import__("asyncio").wait_for(
                        websocket.receive(),timeout=min(remaining,app.state.max_session_seconds))
                except __import__("asyncio").TimeoutError:
                    await websocket.send_json({"event":"blocked","reason":"audio_session_timeout"})
                    await websocket.close(code=1008);return
                if message["type"]=="websocket.disconnect":return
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
                    try:event=json.loads(text)
                    except json.JSONDecodeError:
                        await websocket.send_json({"event":"blocked","reason":"invalid_control_message"})
                        await websocket.close(code=1002);return
                    if not isinstance(event,dict):
                        await websocket.send_json({"event":"blocked","reason":"control_message_must_be_object"})
                        await websocket.close(code=1002);return
                    if event.get("event")=="cancel":
                        await websocket.send_json({"event":"cancelled"})
                        await websocket.close(code=1000);return
                    if event.get("event")=="audio_end":break
                    await websocket.send_json({"event":"blocked","reason":"unknown_control_event"})
                    await websocket.close(code=1002);return
            if not audio_chunks:
                await websocket.send_json({"event":"blocked","reason":"audio_chunks_required"})
                await websocket.close(code=1008);return
            async for result in run_turn(audio_chunks,language,consent,app.state.asr,
                    app.state.text_model,app.state.tts,evidence_ids,
                    timeout_seconds=app.state.timeout_seconds):
                if result.event=="audio_frame":
                    frame=result.payload["audio"]
                    if len(frame)>app.state.max_audio_frame_bytes:
                        await websocket.send_json({"event":"failed","reason":"tts_frame_limit_exceeded"})
                        await websocket.close(code=1009);return
                    await websocket.send_bytes(frame)
                else:
                    await websocket.send_json({"event":result.event,**result.payload})
            await websocket.close(code=1000)
        except WebSocketDisconnect:return
    return app

app=create_app()
