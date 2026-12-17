"""Training curriculum, assessment scoring and LMS-neutral event mapping."""
from collections import defaultdict
MODULES=[
 {"id":"M1","title":"Digital health workflow and safe data handling","hours":2,"objectives":["role boundaries","minimum necessary data","privacy escalation"]},
 {"id":"M2","title":"Offline-first task capture and synchronization","hours":3,"objectives":["capture safely offline","identify sync states","escalate conflicts"]},
 {"id":"M3","title":"Referral and continuity workflow","hours":2,"objectives":["complete referral handoff","confirm acknowledgement","record counter-referral"]},
 {"id":"M4","title":"Supervisor review and data quality","hours":2,"objectives":["review exceptions","correct data-quality issues","avoid unsupported interpretation"]},
 {"id":"M5","title":"AI assistant boundaries and human oversight","hours":2,"objectives":["verify citations","recognize abstention","escalate unsafe output"]}
]
def score_assessment(answers,answer_key,pass_mark=0.8):
 if not answer_key or not 0<pass_mark<=1:raise ValueError("invalid assessment configuration")
 total=len(answer_key);correct=sum(answers.get(k)==v for k,v in answer_key.items())
 return {"correct":correct,"total":total,"score":round(correct/total,4),"pass_mark":pass_mark,"passed":correct/total>=pass_mark}
def lms_event(platform,learner_id,module_id,status,occurred_at):
 if platform not in {"moodle","oppia_mobile"}:raise ValueError("unsupported LMS adapter")
 if not learner_id.strip() or not occurred_at.strip():raise ValueError("learner_id and occurred_at are required")
 if module_id not in {m["id"] for m in MODULES}:raise ValueError("unknown curriculum module")
 if status not in {"enrolled","started","completed","assessment_passed"}:raise ValueError("invalid learning status")
 return {"event_type":"learning_progress","platform":platform,"external_learner_ref":learner_id,"module_id":module_id,"status":status,"occurred_at":occurred_at,"synthetic":True}
def cohort_summary(events):
 groups=defaultdict(set);completed=defaultdict(set)
 for e in events:
  groups[e["module_id"]].add(e["external_learner_ref"])
  if e["status"] in {"completed","assessment_passed"}:completed[e["module_id"]].add(e["external_learner_ref"])
 return [{"module_id":m["id"],"learners":len(groups[m["id"]]),"completed":len(completed[m["id"]]),"completion_pct":round(100*len(completed[m["id"]])/len(groups[m["id"]]),2) if groups[m["id"]] else None} for m in MODULES]
