"""Create reproducible Project 20 batch quality and lineage evidence."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from project_38_public_health_analytics.generate_data import generate_rows
from project_38_public_health_analytics.pipeline import run_etl
from .service import DataQualityObservatory, default_lineage

def build_report():
    rows=generate_rows(12)
    bad_rows=[]
    for index in range(40):
        bad=rows[0].copy(); bad["facility_id"]=f"BAD-{index:03d}"; bad["completeness_pct"]="not-a-number"; bad_rows.append(bad)
    with TemporaryDirectory() as directory:
        summary=run_etl(rows+[rows[0].copy()]+bad_rows,Path(directory)/"analytics.sqlite")
    lineage=default_lineage("p20-benchmark")[:-1]
    return DataQualityObservatory().assess(rows,summary,lineage,"p20-synthetic-batch-001")

def main():
    report=build_report()
    output=Path("project_20_data_quality/output"); output.mkdir(parents=True,exist_ok=True)
    (output/"data-quality-lineage-report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    assert report["rules_evaluated"]==6 and report["finding_count"]>=4
    print(json.dumps({"output":str(output/"data-quality-lineage-report.json"),"findings":report["finding_count"],"dimensions":report["dimension_scores"]},indent=2))
if __name__=="__main__": main()
