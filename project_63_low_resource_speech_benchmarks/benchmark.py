import json
from pathlib import Path
from .evaluate import evaluate_slices
CASES=[
 {"language":"am","dialect":"unspecified","condition":"clean","reference":"ሰላም እንዴት ነዎት","hypothesis":"ሰላም እንዴት ነዎት","data_status":"synthetic"},
 {"language":"am","dialect":"unspecified","condition":"noise-probe","reference":"ሰላም እንዴት ነዎት","hypothesis":"ሰላም እንዴት ነው","data_status":"synthetic"},
 {"language":"om","dialect":"unspecified","condition":"clean","reference":"akkam jirtu","hypothesis":"akkam jirtu","data_status":"synthetic"},
 {"language":"ti","dialect":"unspecified","condition":"clean","reference":"ሰላም","hypothesis":"ሰላም","data_status":"synthetic"}]
def main():
    report=evaluate_slices(CASES)
    out=Path("project_63_low_resource_speech_benchmarks/output");out.mkdir(parents=True,exist_ok=True)
    (out/"speech-benchmark.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print({"utterances":report["utterances"],"audio_model_evaluated":False})
if __name__=="__main__":main()
