import pytest
from project_53_ethiopian_asr_finetune.local_provider import LocalCTCASR

def test_local_model_path_is_required(tmp_path):
    with pytest.raises(FileNotFoundError):LocalCTCASR(str(tmp_path/"missing-model"))
