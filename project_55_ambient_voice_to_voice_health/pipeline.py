"""Turn-based voice orchestration with bounded, safety-gated TTS frame streaming.

The transport accepts bounded audio chunks and returns incremental TTS frames.
ASR and text generation are still complete-request providers; this is not
full-duplex ASR/LLM streaming and no latency improvement is claimed.
"""
from __future__ import annotations
import asyncio
from dataclasses import dataclass
from typing import AsyncIterator,Protocol
from project_62_safety_guardrails_clinical_qa.guardrails import assess_request,assess_response

class ASRProvider(Protocol):
    async def transcribe(self,audio_chunks:list[bytes],language:str)->str:...
class TextProvider(Protocol):
    async def generate(self,text:str,evidence_ids:list[str])->dict:...
class TTSProvider(Protocol):
    async def synthesize(self,text:str,language:str)->AsyncIterator[bytes]:...

@dataclass
class VoiceEvent:
    event:str
    payload:dict

async def run_turn(audio_chunks:list[bytes],language:str,consent_confirmed:bool,
    asr:ASRProvider,text_model:TextProvider,tts:TTSProvider,
    evidence_ids:list[str]|None=None,timeout_seconds:float=20.0)->AsyncIterator[VoiceEvent]:
    if not consent_confirmed:
        yield VoiceEvent("blocked",{"reason":"recording_or_processing_consent_required"});return
    if language not in {"en","am","om"}:
        yield VoiceEvent("blocked",{"reason":"unsupported_language"});return
    if not audio_chunks or any(not isinstance(x,bytes) or not x for x in audio_chunks):
        yield VoiceEvent("blocked",{"reason":"non_empty_audio_chunks_required"});return
    if timeout_seconds<=0 or timeout_seconds>120:
        yield VoiceEvent("blocked",{"reason":"timeout_must_be_between_0_and_120_seconds"});return
    try:
        transcript=await asyncio.wait_for(asr.transcribe(audio_chunks,language),timeout=timeout_seconds)
        if not isinstance(transcript,str) or not transcript.strip():
            yield VoiceEvent("abstained",{"reason":"empty_or_invalid_transcription"});return
        decision=assess_request(transcript,evidence_ids=evidence_ids or [],approved_protocol=False)
        yield VoiceEvent("transcript_ready",{"character_count":len(transcript),"language":language})
        if decision["action"]!="allow_limited":
            yield VoiceEvent("human_review_required",{"reason":decision["reason"],"action":decision["action"]});return
        generated=await asyncio.wait_for(text_model.generate(transcript,evidence_ids or []),timeout=timeout_seconds)
        if not isinstance(generated,dict):
            yield VoiceEvent("abstained",{"reason":"invalid_model_response_structure"});return
        response_text=generated.get("text")
        citations=generated.get("citation_ids")
        safety=assess_response(response_text,citations,evidence_ids or [])
        if safety["action"]!="allow_limited":
            event="human_review_required" if safety["action"]=="human_review_required" else "abstained"
            yield VoiceEvent(event,{"reason":safety["reason"]});return
        yield VoiceEvent("response_ready",{"character_count":len(response_text),"citation_count":len(citations)})
        stream=tts.synthesize(response_text,language).__aiter__()
        while True:
            try:
                frame=await asyncio.wait_for(stream.__anext__(),timeout=timeout_seconds)
            except StopAsyncIteration:
                break
            if isinstance(frame,bytes) and frame:
                yield VoiceEvent("audio_frame",{"bytes":len(frame),"audio":frame})
        yield VoiceEvent("completed",{"response_character_count":len(response_text)})
    except asyncio.TimeoutError:
        yield VoiceEvent("failed",{"reason":"provider_timeout"})
    except Exception as exc:
        # Provider exception details may expose paths, tokens or patient context; do not return them.
        yield VoiceEvent("failed",{"reason":"provider_error","error_type":type(exc).__name__})
