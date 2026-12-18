import pytest
from project_54_ethiopian_tts_finetune.tts import CoquiLocalProvider,SynthesisRequest,validate_request

def test_cloned_voice_requires_consent_and_reference():
    errors=validate_request(SynthesisRequest("hello","am",voice_mode="cloned"))
    assert any("consent" in e for e in errors)
    assert any("reference" in e for e in errors)

def test_generic_voice_request_is_valid():
    assert validate_request(SynthesisRequest("ሰላም","am"))==[]

def test_provider_requires_local_checkpoint(tmp_path):
    provider=CoquiLocalProvider(str(tmp_path/"model.pth"),str(tmp_path/"config.json"))
    with pytest.raises(FileNotFoundError):
        provider.synthesize(SynthesisRequest("hello","am"),str(tmp_path/"out.wav"))

def test_cloned_voice_requires_existing_reference_audio_before_engine_load(tmp_path):
    model=tmp_path/"model.pth";config=tmp_path/"config.json"
    model.write_text("fixture");config.write_text("{}")
    provider=CoquiLocalProvider(str(model),str(config))
    request=SynthesisRequest("hello","am",voice_mode="cloned",
        speaker_reference=str(tmp_path/"missing.wav"),speaker_consent=True)
    with pytest.raises(FileNotFoundError,match="reference audio"):
        provider.synthesize(request,str(tmp_path/"out.wav"))
