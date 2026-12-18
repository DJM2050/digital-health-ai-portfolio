import json
import wave
import pytest
from project_53_ethiopian_asr_finetune.train_ctc import validate_ctc_manifests

def wav(path,value=0):
    frame=int(value).to_bytes(2,"little",signed=True)
    with wave.open(str(path),"wb") as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(16000);f.writeframes(frame*160)
def record(audio_path,speaker,text="ሰላም",language="am"):
    return {"audio_path":str(audio_path),"text":text,"language":language,"speaker_id":speaker,
      "consent_status":"approved","source_permission":"permitted"}

def write(path,rows):
    path.write_text("\n".join(json.dumps(x,ensure_ascii=False) for x in rows)+"\n",encoding="utf-8")

def test_ctc_manifest_requires_local_checkpoint_and_license(tmp_path):
    audio=tmp_path/"a.wav";wav(audio)
    model=tmp_path/"model";model.mkdir()
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    write(train,[record(audio,"speaker-a")]);write(valid,[record(audio,"speaker-b","akkam","om")])
    with pytest.raises(PermissionError):
        validate_ctc_manifests(str(train),str(valid),str(model),False)

def test_train_validation_speaker_leakage_is_rejected(tmp_path):
    audio1=tmp_path/"a.wav";audio2=tmp_path/"b.wav";wav(audio1);wav(audio2)
    model=tmp_path/"model";model.mkdir()
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    write(train,[record(audio1,"speaker-a")]);write(valid,[record(audio2,"speaker-a")])
    with pytest.raises(ValueError,match="speaker leakage"):
        validate_ctc_manifests(str(train),str(valid),str(model),True)

def test_valid_manifests_require_distinct_speakers_and_audio(tmp_path):
    audio1=tmp_path/"a.wav";audio2=tmp_path/"b.wav";wav(audio1,0);wav(audio2,1000)
    model=tmp_path/"model";model.mkdir()
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    write(train,[record(audio1,"speaker-a")]);write(valid,[record(audio2,"speaker-b","akkam","om")])
    result=validate_ctc_manifests(str(train),str(valid),str(model),True)
    assert result["speaker_disjoint"] and result["audio_disjoint"]
    assert result["languages"]==["am","om"]

def test_identical_audio_under_two_paths_is_rejected(tmp_path):
    audio1=tmp_path/"a.wav";audio2=tmp_path/"b.wav";wav(audio1,0);wav(audio2,0)
    model=tmp_path/"model";model.mkdir()
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    write(train,[record(audio1,"speaker-a")]);write(valid,[record(audio2,"speaker-b","akkam","om")])
    with pytest.raises(ValueError,match="audio asset leakage"):
        validate_ctc_manifests(str(train),str(valid),str(model),True)
