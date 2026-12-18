import asyncio
from project_55_ambient_voice_to_voice_health.pipeline import run_turn

class ASR:
    async def transcribe(self,audio_chunks,language):return "summarize this approved public health guidance"
class UnsafeASR:
    async def transcribe(self,audio_chunks,language):return "diagnose my illness and prescribe medication"
class Text:
    async def generate(self,text,evidence_ids):
        return {"text":"Here is a source-grounded summary.","citation_ids":["doc-1"]}
class UnsafeText:
    async def generate(self,text,evidence_ids):
        return {"text":"You should take medication now.","citation_ids":["doc-1"]}
class UncitedText:
    async def generate(self,text,evidence_ids):
        return {"text":"Here is an answer without a source.","citation_ids":[]}
class TTS:
    async def synthesize(self,text,language):
        yield b"frame-1"
        yield b"frame-2"

def collect(*args,**kwargs):
    async def run():return [event async for event in run_turn(*args,**kwargs)]
    return asyncio.run(run())

def test_voice_pipeline_streams_frames_only_after_request_and_response_safety():
    events=collect([b"synthetic-audio"],"am",True,ASR(),Text(),TTS(),["doc-1"])
    assert [e.event for e in events]==["transcript_ready","response_ready","audio_frame","audio_frame","completed"]

def test_voice_pipeline_escalates_clinical_requests_before_generation():
    events=collect([b"synthetic-audio"],"am",True,UnsafeASR(),Text(),TTS(),["doc-1"])
    assert "human_review_required" in [e.event for e in events]
    assert "audio_frame" not in [e.event for e in events]

def test_voice_pipeline_blocks_unsafe_model_response_before_speech():
    events=collect([b"synthetic-audio"],"am",True,ASR(),UnsafeText(),TTS(),["doc-1"])
    assert "human_review_required" in [e.event for e in events]
    assert "audio_frame" not in [e.event for e in events]

def test_voice_pipeline_abstains_on_uncited_model_response():
    events=collect([b"synthetic-audio"],"am",True,ASR(),UncitedText(),TTS(),["doc-1"])
    assert events[-1].event=="abstained"
    assert "audio_frame" not in [e.event for e in events]

def test_voice_pipeline_requires_consent():
    events=collect([b"x"],"am",False,ASR(),Text(),TTS())
    assert events[0].event=="blocked"
