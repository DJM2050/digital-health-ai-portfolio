"""Synthetic governed indicator and cohort analytics."""
import hashlib, json
from collections import defaultdict
from datetime import date

class IndicatorError(ValueError): pass

DEFINITIONS = {
 "synthetic_followup_completion": {
  "version":"1.0.0","title":"Synthetic follow-up completion",
  "numerator":"eligible cohort members with completed follow-up in window",
  "denominator":"unique eligible cohort members indexed in reporting period",
  "unit":"percent","aggregation":"ratio_of_sums","cadence":"monthly",
  "owner":"synthetic-m-and-e-owner","source_fields":["person_key","region","facility","index_date","followup_date","followup_status"],
  "cohort_window_days":30,"followup_window_days":30,"approved":True,
  "approval_scope":"portfolio synthetic demonstration only"
 }
}
def canonical_hash(v):
 return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def validate_definition(key, registry=None):
 d=(registry or DEFINITIONS).get(key)
 if not d: raise IndicatorError("unknown indicator definition")
 required={"version","numerator","denominator","unit","aggregation","cadence","owner","source_fields","cohort_window_days","followup_window_days","approved"}
 if required-set(d): raise IndicatorError("definition missing required fields")
 if d["approved"] is not True: raise IndicatorError("indicator definition is not approved")
 if d["aggregation"]!="ratio_of_sums": raise IndicatorError("only ratio_of_sums is supported")
 if any(not isinstance(d[k],int) or d[k]<1 for k in ("cohort_window_days","followup_window_days")): raise IndicatorError("cohort windows must be positive integers")
 return d
def day(v):
 try: return date.fromisoformat(v)
 except (TypeError,ValueError) as e: raise IndicatorError("dates must use ISO YYYY-MM-DD") from e
def calculate_scorecard(records, definition_id, period_start, period_end, source_provenance=None, suppression_threshold=5):
 d=validate_definition(definition_id); start,end=day(period_start),day(period_end)
 if start>end: raise IndicatorError("period_start must not be after period_end")
 if suppression_threshold<1: raise IndicatorError("suppression threshold must be positive")
 required={"person_key","region","facility","index_date","followup_date","followup_status"}
 seen=set(); eligible=[]; excluded={"outside_cohort_window":0,"duplicate_person_period":0,"invalid_record":0}
 for r in records:
  if not isinstance(r,dict) or required-set(r): excluded["invalid_record"]+=1; continue
  key=(str(r["person_key"]),str(r["index_date"]))
  if key in seen: excluded["duplicate_person_period"]+=1; continue
  seen.add(key)
  try: idx=day(r["index_date"])
  except IndicatorError: excluded["invalid_record"]+=1; continue
  if not start<=idx<=end: excluded["outside_cohort_window"]+=1; continue
  if not all(str(r[k]).strip() for k in ("person_key","region","facility")): excluded["invalid_record"]+=1; continue
  eligible.append(r)
 def success(r):
  if r["followup_status"]!="completed" or not r["followup_date"]: return False
  try: delta=(day(r["followup_date"])-day(r["index_date"])).days
  except IndicatorError: return False
  return 0<=delta<=d["followup_window_days"]
 groups=defaultdict(list)
 for r in eligible: groups[(r["region"],r["facility"])].append(r)
 rows=[]; n=den=0
 for (region,facility),members in sorted(groups.items()):
  num=sum(success(x) for x in members); deno=len(members); n+=num; den+=deno; hide=deno<suppression_threshold
  rows.append({"region":region,"facility":facility,"numerator":None if hide else num,"denominator":None if hide else deno,"value":None if hide else round(100*num/deno,2),"suppressed":hide,"suppression_reason":"denominator_below_threshold" if hide else None})
 hide=den<suppression_threshold
 result={"project":"23","name":"Health Programme Indicator & Cohort Analytics","schema_version":"1.0.0","data_mode":"synthetic-only",
  "indicator":{"id":definition_id,"version":d["version"],"title":d.get("title"),"numerator":d["numerator"],"denominator":d["denominator"],"unit":d["unit"],"aggregation":d["aggregation"],"owner":d["owner"],"approval_scope":d["approval_scope"]},
  "period":{"start":start.isoformat(),"end":end.isoformat(),"cadence":d["cadence"]},
  "cohort":{"eligible_members":den,"cohort_window_days":d["cohort_window_days"],"followup_window_days":d["followup_window_days"],"unique_key":["person_key","index_date"],"exclusions":excluded},
  "overall":{"numerator":None if hide else n,"denominator":None if hide else den,"value":None if hide else round(100*n/den,2) if den else None,"suppressed":hide,"suppression_reason":"denominator_below_threshold" if hide else None},
  "disaggregation":{"dimensions":["region","facility"],"small_cell_threshold":suppression_threshold,"rows":rows},
  "quality":{"aggregation_note":"ratio of summed numerators to summed denominators; not mean of facility percentages","invalid_records":excluded["invalid_record"],"duplicates_excluded":excluded["duplicate_person_period"]},
  "provenance":source_provenance or {"source":"project23.synthetic_fixture"},
  "limitations":["synthetic data and illustrative definitions, not official Ministry of Health or partner indicators","suppression threshold is illustrative, not an approved privacy standard","no patient identifiers, clinical interpretation, causal inference or programme impact claim","no live DHIS2, eCHIS, OpenHIM, FHIR or production data connection"]}
 result["reproducibility"]={"definition_sha256":canonical_hash(d),"input_sha256":canonical_hash(records),"scorecard_sha256":canonical_hash(result)}
 return result
