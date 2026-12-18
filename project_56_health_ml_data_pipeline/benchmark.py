import json
from pathlib import Path
from .pipeline import build_manifest,split_by_speaker

def main():
    rows=[]
    for i in range(60):
        speaker=f"synthetic-speaker-{i}"
        rows.append({"record_id":f"record-{i}","modality":"audio" if i%2 else "text",
          "language":["am","om","ti"][i%3],"source_reference":"synthetic-fixture",
          "permission_status":"approved","content_sha256":f"{i+1:064x}","license_id":"synthetic-fixture",\n          "rights_status":"approved","consent_status":"documented_not_required","annotation_status":"reviewed",
          "speaker_id":speaker if i%2 else None})
    manifest=build_manifest(rows);split=split_by_speaker(rows)
    report={"manifest":manifest,"split":{"train":split["train_count"],"test":split["test_count"],
      "speaker_disjoint":split["speaker_disjoint"]},"dataset_mode":"synthetic-metadata-only",
      "augmentation_executed":False,"audio_or_patient_payloads_present":False}
    out=Path("project_56_health_ml_data_pipeline/output");out.mkdir(parents=True,exist_ok=True)
    (out/"dataset-manifest.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print({"records":manifest["record_count"],"speaker_disjoint":split["speaker_disjoint"]})
if __name__=="__main__":main()
