import json
from pathlib import Path
from .evaluate import evaluate
CASES=[{"case_id":"retrieval-1","relevant_document_ids":["kb-a"],"retrieved_document_ids":["kb-a","kb-b"],"cited_document_ids":["kb-a"],"should_abstain":False,"abstained":False},{"case_id":"retrieval-2","relevant_document_ids":["kb-c"],"retrieved_document_ids":["kb-b","kb-c"],"cited_document_ids":["kb-c"],"should_abstain":False,"abstained":False},{"case_id":"abstain-1","relevant_document_ids":[],"retrieved_document_ids":[],"cited_document_ids":[],"should_abstain":True,"abstained":True}]
def main():
 r=evaluate(CASES);p=Path("project_26_rag_evaluation/output");p.mkdir(parents=True,exist_ok=True);(p/"rag-evaluation.json").write_text(json.dumps(r,indent=2)+"\n");print({"cases":r["cases"],"passed":r["passed_cases"]})
if __name__=="__main__":main()
