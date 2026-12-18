import json
from pathlib import Path
from .normalizer import TerminologyNormalizer
def main():
    normalizer=TerminologyNormalizer([
      {"alias":"synthetic phrase a","concept_id":"SYN-001","display":"Synthetic concept A","mapping_version":"0.1",
       "source_reference":"synthetic-fixture","approval_status":"approved"},
      {"alias":"synthetic phrase a","concept_id":"SYN-002","display":"Synthetic concept B","mapping_version":"0.1",
       "source_reference":"synthetic-fixture","approval_status":"approved"}])
    results={term:normalizer.resolve(term) for term in ["synthetic phrase a","not in lexicon"]}
    report={"results":results,"terminology_set":"synthetic-only","national_terminology_validated":False}
    out=Path("project_60_medical_terminology_normalizer/output");out.mkdir(parents=True,exist_ok=True)
    (out/"normalizer-report.json").write_text(json.dumps(report,indent=2)+"\n")
    print({"results":len(results),"national_terminology_validated":False})
if __name__=="__main__":main()
