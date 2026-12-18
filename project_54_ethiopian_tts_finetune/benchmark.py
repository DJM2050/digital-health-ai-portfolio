import json
from pathlib import Path
from .tts import SynthesisRequest,validate_request
def main():
    cases=[SynthesisRequest("ሰላም","am"),SynthesisRequest("Hello","en",voice_mode="cloned")]
    report={"requests":[{"language":x.language,"errors":validate_request(x)} for x in cases],
      "audio_generated":False,"model_finetuned":False,"dataset":"synthetic request fixtures"}
    out=Path("project_54_ethiopian_tts_finetune/output");out.mkdir(parents=True,exist_ok=True)
    (out/"tts-readiness.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
    print({"audio_generated":False,"requests":len(cases)})
if __name__=="__main__":main()
