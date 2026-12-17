"""Deterministic synthetic Project 23 benchmark."""
import json
from pathlib import Path
from .analytics import calculate_scorecard
def synthetic_records():
 rows=[]
 for ri,region in enumerate(["North","South","East","West"]):
  for i in range(12):
   day=1+i%20; done=(i+ri)%4!=0
   rows.append({"person_key":f"synthetic-{region.lower()}-{i:03d}","region":region,"facility":f"{region}-Facility-{1+i%2}","index_date":f"2026-01-{day:02d}","followup_date":f"2026-02-{day:02d}" if done else None,"followup_status":"completed" if done else "not_completed"})
 rows.extend([dict(rows[0]),{**rows[1],"person_key":"outside-window","index_date":"2025-12-20"}])
 return rows
def build_report():
 return calculate_scorecard(synthetic_records(),"synthetic_followup_completion","2026-01-01","2026-01-31",{"source":"project23.synthetic_fixture","source_batch_id":"p23-cohort-2026-01","source_contract":"project23-cohort-v1","upstream_observed_data":False})
def main():
 report=build_report(); out=Path("project_23_indicator_analytics/output"); out.mkdir(parents=True,exist_ok=True)
 path=out/"indicator-cohort-scorecard.json"; path.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
 assert report["cohort"]["eligible_members"]==48 and report["overall"]["value"] is not None
 print(json.dumps({"output":str(path),"eligible":report["cohort"]["eligible_members"],"overall":report["overall"]},indent=2))
if __name__=="__main__": main()
