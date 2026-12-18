import json
from pathlib import Path
from .experiment import ExperimentSpec, build_lora_plan

def main():
    spec=ExperimentSpec("synthetic-plan-001","synthetic/local-model-fixture","fixture-revision",
        "Apache-2.0","a"*64,("am","om"),dataset_permission="approved",evaluation_split_disjoint=True)
    report={"experiment_plan":build_lora_plan(spec),"benchmark_data":"synthetic metadata only",
            "model_loaded":False,"training_executed":False}
    out=Path("project_52_clinical_llm_finetune/output");out.mkdir(parents=True,exist_ok=True)
    (out/"adaptation-plan.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print({"training_executed":False,"plan_created":True})
if __name__=="__main__":main()
