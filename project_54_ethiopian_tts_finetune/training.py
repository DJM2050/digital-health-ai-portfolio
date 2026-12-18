"""Consent- and provenance-aware Coqui VITS single-speaker dataset preparation.

The module stages user-provided WAV recordings into Coqui LJSpeech metadata
format and can invoke a local Coqui trainer with an explicit local config.
It does not download datasets, checkpoints or model weights.
"""
from __future__ import annotations
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import wave
from pathlib import Path

_LANGUAGES={"am","om","ti"}
_ID=re.compile(r"^[A-Za-z0-9_.-]{1,80}$")

def _read_manifest(path:str,label:str)->list[dict]:
    file=Path(path)
    if not file.is_file():raise FileNotFoundError(f"{label} TTS manifest not found")
    rows=[]
    for line_no,line in enumerate(file.read_text(encoding="utf-8").splitlines(),1):
        if not line.strip():continue
        try:row=json.loads(line)
        except json.JSONDecodeError as exc:raise ValueError(f"{label} invalid JSON on line {line_no}") from exc
        required=("record_id","audio_path","text","language","speaker_id","speaker_consent",
                  "voice_use_scope","source_permission","transcript_review_status",
                  "transcript_reviewer_id","transcript_review_reference","source_reference")
        for key in required:
            if not isinstance(row.get(key),str) or not row[key].strip():
                raise ValueError(f"{label} line {line_no}: {key} is required")
        if not _ID.fullmatch(row["record_id"]):raise ValueError(f"{label} line {line_no}: unsafe record_id")
        if row["language"] not in _LANGUAGES:raise ValueError(f"{label} line {line_no}: unsupported language")
        if row["speaker_consent"]!="approved" or row["voice_use_scope"]!="tts_training":
            raise PermissionError(f"{label} line {line_no}: explicit TTS-training speaker consent is required")
        if row["source_permission"]!="permitted" or row["transcript_review_status"]!="approved":
            raise PermissionError(f"{label} line {line_no}: audio/text rights and transcript approval are required")
        if "|" in row["text"] or "\n" in row["text"] or "\r" in row["text"]:
            raise ValueError(f"{label} line {line_no}: transcript cannot contain LJSpeech delimiter/newline")
        audio=Path(row["audio_path"])
        if not audio.is_file() or audio.suffix.lower()!=".wav":
            raise FileNotFoundError(f"{label} line {line_no}: existing WAV file required")
        digest=hashlib.sha256(audio.read_bytes()).hexdigest()
        if row.get("audio_sha256") and row["audio_sha256"]!=digest:
            raise ValueError(f"{label} line {line_no}: audio checksum mismatch")
        try:
            with wave.open(str(audio),"rb") as wav:
                if wav.getcomptype()!="NONE":raise ValueError("WAV must use uncompressed PCM")
                if wav.getnchannels()!=1:raise ValueError("WAV must be mono")
                rate=wav.getframerate()
                duration=wav.getnframes()/rate
        except (wave.Error,EOFError) as exc:
            raise ValueError(f"{label} line {line_no}: invalid PCM WAV") from exc
        if duration<=0 or duration>1800:raise ValueError(f"{label} line {line_no}: audio duration must be between 0 and 1800 seconds")
        row["audio_sha256"]=digest
        row["sample_rate_hz"]=rate
        row["_duration_seconds"]=duration
        rows.append(row)
    if not rows:raise ValueError(f"{label} TTS manifest is empty")
    return rows

def prepare_coqui_ljspeech_dataset(train_manifest:str,validation_manifest:str,output_dir:str,
                                   expected_sample_rate:int=22050)->dict:
    if expected_sample_rate not in {16000,22050,24000,44100,48000}:
        raise ValueError("unsupported expected_sample_rate")
    train=_read_manifest(train_manifest,"training")
    validation=_read_manifest(validation_manifest,"validation")
    all_rows=train+validation
    languages={x["language"] for x in all_rows}
    speakers={x["speaker_id"] for x in all_rows}
    if len(languages)!=1:raise ValueError("prepare one language per single-speaker VITS experiment")
    if len(speakers)!=1:raise ValueError("this LJSpeech preparation path supports one speaker per experiment")
    if any(x["sample_rate_hz"]!=expected_sample_rate for x in all_rows):
        raise ValueError("all WAV files must already match expected_sample_rate; resampling is not performed")
    if {x["record_id"] for x in train}&{x["record_id"] for x in validation}:
        raise ValueError("record_id leakage across train/validation")
    if {x["audio_sha256"] for x in train}&{x["audio_sha256"] for x in validation}:
        raise ValueError("audio asset leakage across train/validation")
    root=Path(output_dir).expanduser().resolve()
    wav_dir=root/"wavs";wav_dir.mkdir(parents=True,exist_ok=True)
    metadata={}
    for split,rows in (("train",train),("val",validation)):
        output=root/f"metadata_{split}.csv"
        metadata_rows=[]
        with output.open("w",encoding="utf-8",newline="") as stream:
            writer=csv.writer(stream,delimiter="|",lineterminator="\n")
            for row in rows:
                filename=f'{row["record_id"]}_{row["audio_sha256"][:10]}.wav'
                target=wav_dir/filename
                source=Path(row["audio_path"]).resolve()
                if source!=target.resolve():
                    if not target.exists():shutil.copyfile(source,target)
                    if hashlib.sha256(target.read_bytes()).hexdigest()!=row["audio_sha256"]:
                        raise ValueError("staged audio checksum mismatch")
                writer.writerow([filename,row["text"],row["text"]])
                metadata_rows.append({"record_id":row["record_id"],"filename":filename,
                    "audio_sha256":row["audio_sha256"],"duration_seconds":row["_duration_seconds"]})
        metadata[split]={"records":len(rows),"file":output.name,"rows":metadata_rows}
    manifest={"dataset_format":"Coqui LJSpeech metadata","language":next(iter(languages)),
      "speaker_id_sha256":hashlib.sha256(next(iter(speakers)).encode()).hexdigest(),
      "sample_rate_hz":expected_sample_rate,"train":metadata["train"],"validation":metadata["val"],
      "audio_payloads_staged":True,"source_permission":"approved","speaker_consent":"approved",
      "single_speaker_only":True,"speaker_generalization_evaluated":False}
    canonical=json.dumps(manifest,sort_keys=True,separators=(",",":"),ensure_ascii=False)
    manifest["manifest_sha256"]=hashlib.sha256(canonical.encode()).hexdigest()
    (root/"dataset-manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return {"output_dir":str(root),"language":manifest["language"],"sample_rate_hz":expected_sample_rate,
      "train_records":len(train),"validation_records":len(validation),"manifest_sha256":manifest["manifest_sha256"],
      "metadata_train":str(root/"metadata_train.csv"),"metadata_val":str(root/"metadata_val.csv"),
      "speaker_generalization_evaluated":False}

def run_local_coqui_training(config_path:str,dataset_dir:str,model_license_approved:bool=False,
                             model_license_reference:str|None=None,timeout_seconds:int=3600)->dict:
    if not model_license_approved or not model_license_reference:
        raise PermissionError("reviewed model licence approval and reference are required")
    if timeout_seconds<60 or timeout_seconds>24*3600:
        raise ValueError("timeout_seconds must be between 60 and 86400")
    config_file=Path(config_path).expanduser().resolve()
    root=Path(dataset_dir).expanduser().resolve()
    if not config_file.is_file() or not root.is_dir():
        raise FileNotFoundError("local Coqui config and prepared dataset directory are required")
    config=json.loads(config_file.read_text(encoding="utf-8"))
    manifest=json.loads((root/"dataset-manifest.json").read_text(encoding="utf-8"))
    if config.get("audio",{}).get("sample_rate")!=manifest["sample_rate_hz"]:
        raise ValueError("Coqui config audio.sample_rate must match staged dataset sample rate")
    datasets=config.get("datasets")
    if not isinstance(datasets,list) or not datasets:
        raise ValueError("Coqui config must define a datasets entry")
    matching=[x for x in datasets if Path(x.get("path","")).expanduser().resolve()==root]
    if not matching:raise ValueError("Coqui config dataset path must point to the prepared local dataset")
    selected=matching[0]
    if selected.get("formatter")!="ljspeech":
        raise ValueError("this training entry point supports the LJSpeech formatter only")
    if selected.get("meta_file_train")!="metadata_train.csv" or selected.get("meta_file_val")!="metadata_val.csv":
        raise ValueError("Coqui dataset config must reference metadata_train.csv and metadata_val.csv")
    restore_path=config.get("restore_path")
    if restore_path and not Path(restore_path).expanduser().is_file():
        raise FileNotFoundError("restore_path must be a local checkpoint; remote checkpoint download disabled")
    try:import TTS
    except ImportError as exc:raise RuntimeError("install the optional local Coqui TTS training runtime before use") from exc
    package_root=Path(TTS.__file__).resolve().parent
    entry=package_root/"bin"/"train_tts.py"
    if not entry.is_file():raise RuntimeError("installed Coqui package does not expose expected train_tts.py entry point")
    command=[sys.executable,str(entry),"--config_path",str(config_file)]
    result=subprocess.run(command,cwd=str(config_file.parent),capture_output=True,text=True,
                          timeout=timeout_seconds,check=False)
    log_path=root/"coqui-training.log"
    log_path.write_text((result.stdout or "")+"\n--- STDERR ---\n"+(result.stderr or ""),encoding="utf-8")
    if result.returncode:raise RuntimeError(f"Coqui training failed with exit code {result.returncode}; inspect {log_path}")
    return {"training_completed":True,"training_log":str(log_path),"config_path":str(config_file),
      "model_license_reference":model_license_reference,"clinical_validation":"not_performed",
      "supported_recipe":"single-speaker Coqui LJSpeech-compatible VITS config"}
