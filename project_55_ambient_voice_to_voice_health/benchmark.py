import asyncio,json
from pathlib import Path
from .pipeline import run_turn
class ASR:
    async def transcribe(self,audio_chunks,language):return "summarize approved public health information"
class Text:
    async def generate(self,text,evidence_ids):
        return {"text":"Source-linked general information.","citation_ids":evidence_ids}
class TTS:
    async def synthesize(self,text,language):
        yield b"synthetic-frame"
async def run():
    return [x async for x in run_turn([b"synthetic-audio"],"am",True,ASR(),Text(),TTS(),["synthetic-source"])]
def main():
    events=asyncio.run(run())
    report={"events":[{"event":x.event,"payload":{k:v for k,v in x.payload.items() if k!="audio"}} for x in events],
      "audio_payloads":"synthetic-transient-bytes","full_duplex_streaming":False,"latency_claim":False,
      "response_safety_gate":True}
    out=Path("project_55_ambient_voice_to_voice_health/output");out.mkdir(parents=True,exist_ok=True)
    (out/"voice-pipeline-report.json").write_text(json.dumps(report,indent=2)+"\n")
    print({"events":len(events),"latency_claim":False,"response_safety_gate":True})
if __name__=="__main__":main()
