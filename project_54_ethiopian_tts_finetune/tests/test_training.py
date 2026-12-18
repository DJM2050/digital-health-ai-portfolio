import json
import wave
import pytest
from project_54_ethiopian_tts_finetune.training import prepare_coqui_ljspeech_dataset

def wav(path,value):
    frame=int(value).to_bytes(2,"little",signed=True)
    with wave.open(str(path),"wb") as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(22050);f.writeframes(frame*2205)

def row(path,record_id,text):
    return {"record_id":record_id,"audio_path":str(path),"text":text,"language":"am",
      "speaker_id":"synthetic-speaker-1","speaker_consent":"approved","voice_use_scope":"tts_training",
      "source_permission":"permitted","transcript_review_status":"approved",
      "transcript_reviewer_id":"reviewer-1","transcript_review_reference":"synthetic-review-1",
      "source_reference":"synthetic-fixture"}

def write(path,rows):
    path.write_text("\n".join(json.dumps(x,ensure_ascii=False) for x in rows)+"\n",encoding="utf-8")

def test_prepare_coqui_dataset_stages_audio_and_metadata(tmp_path):
    a=tmp_path/"a.wav";b=tmp_path/"b.wav";wav(a,1);wav(b,2)
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    write(train,[row(a,"train-1","ሰላም")]);write(valid,[row(b,"valid-1","እንዴት ነዎት")])
    out=tmp_path/"prepared"
    result=prepare_coqui_ljspeech_dataset(str(train),str(valid),str(out))
    assert result["train_records"]==1 and result["validation_records"]==1
    assert (out/"metadata_train.csv").is_file() and (out/"metadata_val.csv").is_file()
    assert len(list((out/"wavs").glob("*.wav")))==2

def test_tts_requires_explicit_speaker_consent(tmp_path):
    a=tmp_path/"a.wav";b=tmp_path/"b.wav";wav(a,1);wav(b,2)
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    item=row(a,"train-1","ሰላም");item["speaker_consent"]="pending"
    write(train,[item]);write(valid,[row(b,"valid-1","እንዴት")])
    with pytest.raises(PermissionError,match="speaker consent"):
        prepare_coqui_ljspeech_dataset(str(train),str(valid),str(tmp_path/"out"))

def test_tts_rejects_identical_audio_across_splits(tmp_path):
    a=tmp_path/"a.wav";b=tmp_path/"b.wav";wav(a,1);wav(b,1)
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    write(train,[row(a,"train-1","ሰላም")]);write(valid,[row(b,"valid-1","እንዴት")])
    with pytest.raises(ValueError,match="audio asset leakage"):
        prepare_coqui_ljspeech_dataset(str(train),str(valid),str(tmp_path/"out"))

def test_tts_rejects_multiple_languages_for_single_speaker_recipe(tmp_path):
    a=tmp_path/"a.wav";b=tmp_path/"b.wav";wav(a,1);wav(b,2)
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    first=row(a,"train-1","ሰላም");second=row(b,"valid-1","Hello");second["language"]="om"
    write(train,[first]);write(valid,[second])
    with pytest.raises(ValueError,match="one language"):
        prepare_coqui_ljspeech_dataset(str(train),str(valid),str(tmp_path/"out"))

def test_tts_rejects_unsafe_ljspeech_delimiter(tmp_path):
    a=tmp_path/"a.wav";b=tmp_path/"b.wav";wav(a,1);wav(b,2)
    train=tmp_path/"train.jsonl";valid=tmp_path/"valid.jsonl"
    write(train,[row(a,"train-1","bad|delimiter")]);write(valid,[row(b,"valid-1","okay")])
    with pytest.raises(ValueError,match="delimiter"):
        prepare_coqui_ljspeech_dataset(str(train),str(valid),str(tmp_path/"out"))
