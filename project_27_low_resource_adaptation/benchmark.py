import json
from pathlib import Path
from .experiment import prepare_corpus,split_by_content_hash,lora_config,corpus_manifest
def main():
 rows=[{"text":f"synthetic permitted language example {i} with sufficient content","language":"xx" if i%2 else "yy","source_permission":"permitted"} for i in range(30)]
 clean=prepare_corpus(rows);s=split_by_content_hash(clean)
 r={"manifest":corpus_manifest(clean),"split":{"train":s["train_count"],"test":s["test_count"],"method":s["split_method"]},"adapter_configuration":lora_config(),"training_executed":False,"reason":"No model or tokenizer is downloaded in the benchmark."}
 p=Path("project_27_low_resource_adaptation/output");p.mkdir(parents=True,exist_ok=True);(p/"adaptation-plan.json").write_text(json.dumps(r,indent=2)+"\n");print(r["split"])
if __name__=="__main__":main()
