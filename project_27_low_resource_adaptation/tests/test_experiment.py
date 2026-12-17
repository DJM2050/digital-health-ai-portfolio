import pytest
from project_27_low_resource_adaptation.experiment import prepare_corpus,split_by_content_hash,lora_config
def corpus():return [{"text":f"approved sample content record number {i}","language":"am","source_permission":"permitted"} for i in range(30)]
def test_permission_dedup_and_deterministic_split():
 r=prepare_corpus(corpus()+[corpus()[0]]);assert len(r)==30
 a,b=split_by_content_hash(r),split_by_content_hash(r)
 assert a["train"]==b["train"] and a["test"]==b["test"] and a["test"]
def test_unpermitted_source_rejected():
 with pytest.raises(ValueError):prepare_corpus([{"text":"this is a long enough example","language":"om","source_permission":"unknown"}])
def test_adapter_config_is_explicit_and_no_default_download():
 c=lora_config();assert c["method"]=="LoRA" and c["r"]==8 and c["default_model_download"] is False
