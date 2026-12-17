"""Deterministic retrieval, citation and abstention evaluation."""
def evaluate(cases):
 if not cases: raise ValueError("evaluation cases cannot be empty")
 rows=[]
 for c in cases:
  expected=set(c["relevant_document_ids"]); ranked=c["retrieved_document_ids"]; cited=set(c["cited_document_ids"])
  hits=[i+1 for i,x in enumerate(ranked) if x in expected]
  recall=len(expected.intersection(ranked))/len(expected) if expected else 0
  precision=sum(x in expected for x in cited)/len(cited) if cited else 0
  mrr=1/min(hits) if hits else 0
  abstention_correct=(c["abstained"] is True) if c["should_abstain"] else (c["abstained"] is False)
  retrieval_ok=(not expected and c["should_abstain"] and not ranked) or (bool(expected) and recall>=c.get("minimum_recall",0.5))
  rows.append({"case_id":c["case_id"],"recall":round(recall,4),"reciprocal_rank":round(mrr,4),"citation_precision":round(precision,4),"abstention_correct":abstention_correct,"pass":retrieval_ok and abstention_correct})
 n=len(rows)
 return {"suite":"p26-synthetic-grounding-v1","cases":n,"mean_recall":round(sum(x["recall"] for x in rows)/n,4),"mrr":round(sum(x["reciprocal_rank"] for x in rows)/n,4),"citation_precision":round(sum(x["citation_precision"] for x in rows)/n,4),"abstention_accuracy":round(sum(x["abstention_correct"] for x in rows)/n,4),"passed_cases":sum(x["pass"] for x in rows),"results":rows,"limitations":["synthetic authored cases; no independent expert adjudication","metrics do not establish clinical correctness or safe deployment","citation precision checks document identifiers, not semantic entailment"]}
