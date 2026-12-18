import json
from pathlib import Path
from .speech import score_transcripts
CASES=[
 {"case_id":"am-1","language":"am","reference":"ሰላም እንዴት ነዎት","hypothesis":"ሰላም እንዴት ነዎት"},
 {"case_id":"om-1","language":"om","reference":"akkam jirtu","hypothesis":"akkam jirta"},
 {"case_id":"ti-1","language":"ti","reference":"ሰላም","hypothesis":"ሰላም"}]
def main():
    report=score_transcripts(CASES)
    report.update({"dataset":"hand-authored synthetic text fixtures","audio_processed":False,
      "model_finetuned":False,"representative_language_benchmark":False})
    out=Path("project_53_ethiopian_asr_finetune/output");out.mkdir(parents=True,exist_ok=True)
    (out/"transcript-benchmark.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print({"utterances":report["total_utterances"],"audio_processed":False})
if __name__=="__main__":main()
