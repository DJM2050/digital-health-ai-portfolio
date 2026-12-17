import json
from pathlib import Path
from .training import MODULES,lms_event,cohort_summary,score_assessment
def main():
 events=[lms_event("moodle","learner-01","M1","enrolled","2026-12-01"),lms_event("moodle","learner-01","M1","completed","2026-12-02"),lms_event("oppia_mobile","learner-02","M1","started","2026-12-02")]
 r={"curriculum":MODULES,"cohort_summary":cohort_summary(events),"sample_assessment":score_assessment({"q1":"a","q2":"b"},{"q1":"a","q2":"b"}),"lms_live_connection":False,"data_mode":"synthetic-only"}
 p=Path("project_34_training_tot/output");p.mkdir(parents=True,exist_ok=True);(p/"training-adoption-report.json").write_text(json.dumps(r,indent=2)+"\n");print({"modules":len(MODULES),"events":len(events)})
if __name__=="__main__":main()
