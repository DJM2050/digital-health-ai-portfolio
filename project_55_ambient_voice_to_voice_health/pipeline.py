"""Turn-based voice orchestration with incremental, safety-gated TTS frames.

ASR and text generation are request/response stages in this baseline. Only TTS
output is yielded incrementally; low-latency full-duplex streaming is not claimed.
"""
from __future__ import annotations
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
    evidence_ids:list[str]|None=None)->AsyncIterator[VoiceEvent]:
    if not consent_confirmed:
        yield VoiceEvent("blocked",{"reason":"recording_or_processing_consent_required"});return
    if not audio_chunks or any(not isinstance(x,bytes) or not x for x in audio_chunks):
        yield VoiceEvent("blocked",{"reason":"non_empty_audio_chunks_required"});return
    transcript=await asr.transcribe(audio_chunks,language)
    decision=assess_request(transcript,evidence_ids=evidence_ids or [],approved_protocol=False)
    yield VoiceEvent("transcript_ready",{"character_count":len(transcript),"language":language})
    if decision["action"]!="allow_limited":
        yield VoiceEvent("human_review_required",{"reason":decision["reason"],"action":decision["action"]});return
    generated=await text_model.generate(transcript,evidence_ids or [])
    if not isinstance(generated,dict):
        yield VoiceEvent("abstained",{"reason":"invalid_model_response_structure"});return
    response_text=generated.get("text")
    citations=generated.get("citation_ids")
    safety=assess_response(response_text,citations,evidence_ids or [])
    if safety["action"]!="allow_limited":
        event="human_review_required" if safety["action"]=="human_review_required" else "abstained"
        yield VoiceEvent(event,{"reason":safety["reason"]});return
    yield VoiceEvent("response_ready",{"character_count":len(response_text),"citation_count":len(citations)})
    async for frame in tts.synthesize(response_text,language):
        if isinstance(frame,bytes) and frame:
            yield VoiceEvent("audio_frame",{"bytes":len(frame),"audio":frame})
    yield VoiceEvent("completed",{"response_character_count":len(response_text)})
