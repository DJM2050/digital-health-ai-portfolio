"""Synthetic clinical-safety hazard register and control verification workflow.

This is a governance workflow demonstration, not clinical risk determination.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json, uuid

class SafetyError(ValueError): pass

def stamp(): return datetime.now(timezone.utc).isoformat()
def required(value,name,limit=2000):
    if not isinstance(value,str) or not value.strip() or len(value)>limit:
        raise SafetyError(f"{name} is required (maximum {limit} characters)")
    return value.strip()
def rating(severity,likelihood):
    if type(severity) is not int or type(likelihood) is not int or not 1<=severity<=5 or not 1<=likelihood<=5:
        raise SafetyError("severity and likelihood must be integers from 1 to 5")
    score=severity*likelihood
    band="low" if score<=4 else "moderate" if score<=9 else "high" if score<=16 else "critical"
    return {"severity":severity,"likelihood":likelihood,"score":score,"band":band}

class HazardRegister:
    def __init__(self):
        self.hazards={}; self.events=[]; self._last_hash="0"*64
    def _event(self,hazard_id,action,actor,details=None):
        body={"sequence":len(self.events)+1,"hazard_id":hazard_id,"action":action,"actor_id":actor,"at":stamp(),"details":details or {},"previous_hash":self._last_hash}
        body["event_hash"]=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
        self._last_hash=body["event_hash"]; self.events.append(body)
    def _get(self,hazard_id):
        if hazard_id not in self.hazards: raise SafetyError("hazard not found")
        return self.hazards[hazard_id]
    def create(self,hazard_id,title,hazardous_situation,harm,affected_users,system_component,author_id,linked_requirements=None):
        hid=required(hazard_id,"hazard_id",128)
        if hid in self.hazards: raise SafetyError("hazard_id already exists")
        if linked_requirements is not None and (not isinstance(linked_requirements,list) or any(not isinstance(x,str) or not x.strip() for x in linked_requirements)):
            raise SafetyError("linked_requirements must be a list of non-empty strings")
        item={"hazard_id":hid,"title":required(title,"title",256),"hazardous_situation":required(hazardous_situation,"hazardous_situation"),"harm":required(harm,"harm"),"affected_users":required(affected_users,"affected_users",512),"system_component":required(system_component,"system_component",256),"linked_requirements":linked_requirements or [],"author_id":required(author_id,"author_id",128),"status":"identified","initial_risk":None,"residual_risk":None,"controls":[],"risk_decision":None,"created_at":stamp(),"updated_at":stamp()}
        self.hazards[hid]=item; self._event(hid,"hazard_identified",author_id); return self.get(hid)
    def assess(self,hazard_id,actor_id,severity,likelihood,rationale):
        h=self._get(hazard_id)
        if h["status"] in {"accepted","closed"}: raise SafetyError("hazard is not open for assessment")
        r=rating(severity,likelihood); r["rationale"]=required(rationale,"assessment rationale")
        if h["initial_risk"] is None: h["initial_risk"]=r
        h["residual_risk"]=r; h["status"]="assessed" if not h["controls"] else "mitigating"; h["updated_at"]=stamp()
        self._event(hazard_id,"risk_assessed",actor_id,{"risk":r}); return self.get(hazard_id)
    def add_control(self,hazard_id,control_id,description,control_type,owner_id,actor_id):
        h=self._get(hazard_id)
        if h["status"] in {"accepted","closed"}: raise SafetyError("hazard is not open for controls")
        cid=required(control_id,"control_id",128)
        if any(c["control_id"]==cid for c in h["controls"]): raise SafetyError("control_id already exists")
        if control_type not in {"preventive","detective","mitigating","recovery"}: raise SafetyError("unsupported control_type")
        c={"control_id":cid,"description":required(description,"description"),"control_type":control_type,"owner_id":required(owner_id,"owner_id",128),"status":"planned","verification_evidence":None,"verified_by":None,"created_at":stamp()}
        h["controls"].append(c); h["status"]="mitigating"; h["updated_at"]=stamp()
        self._event(hazard_id,"control_added",actor_id,{"control_id":cid,"control_type":control_type}); return self.get(hazard_id)
    def verify_control(self,hazard_id,control_id,reviewer_id,outcome,evidence_reference):
        h=self._get(hazard_id); c=self._control(h,control_id)
        if outcome not in {"pass","fail"}: raise SafetyError("outcome must be pass or fail")
        if reviewer_id==c["owner_id"]: raise SafetyError("control owner cannot independently verify own control")
        c["status"]="verified" if outcome=="pass" else "failed"; c["verified_by"]=required(reviewer_id,"reviewer_id",128)
        c["verification_evidence"]=required(evidence_reference,"evidence_reference",512)
        h["updated_at"]=stamp(); self._event(hazard_id,"control_"+outcome,reviewer_id,{"control_id":control_id,"evidence_reference":evidence_reference})
        return self.get(hazard_id)
    def decide(self,hazard_id,reviewer_id,decision,role,rationale,expiry=None):
        h=self._get(hazard_id)
        if role not in {"safety_officer","safety_committee"}: raise SafetyError("reviewer role not permitted")
        if reviewer_id==h["author_id"]: raise SafetyError("hazard author cannot approve own risk decision")
        if h["residual_risk"] is None: raise SafetyError("risk assessment is required")
        verified=[c for c in h["controls"] if c["status"]=="verified"]
        if not verified: raise SafetyError("at least one independently verified control is required")
        band=h["residual_risk"]["band"]
        if decision not in {"accept","return_for_treatment"}: raise SafetyError("decision must be accept or return_for_treatment")
        if decision=="accept":
            if band=="critical": raise SafetyError("critical residual risk cannot be accepted in this workflow")
            if band=="high" and role!="safety_committee": raise SafetyError("high residual risk requires safety_committee")
            if band in {"moderate","low"} and role not in {"safety_officer","safety_committee"}: raise SafetyError("authorized safety reviewer required")
            if not expiry: raise SafetyError("risk acceptance requires a review expiry date")
            try: expiry_dt=datetime.fromisoformat(expiry.replace("Z","+00:00"))
            except Exception as exc: raise SafetyError("expiry must be ISO-8601 with timezone") from exc
            if expiry_dt.tzinfo is None or expiry_dt<=datetime.now(timezone.utc): raise SafetyError("expiry must be a future timezone-aware date")
            h["status"]="accepted"; h["risk_decision"]={"decision":"accepted","reviewer_id":reviewer_id,"reviewer_role":role,"rationale":required(rationale,"decision rationale"),"expires_at":expiry_dt.astimezone(timezone.utc).isoformat(),"at":stamp()}
        else:
            h["status"]="mitigating"; h["risk_decision"]={"decision":"returned_for_treatment","reviewer_id":reviewer_id,"reviewer_role":role,"rationale":required(rationale,"decision rationale"),"at":stamp()}
        h["updated_at"]=stamp(); self._event(hazard_id,"risk_"+decision,reviewer_id,{"residual_band":band,"role":role})
        return self.get(hazard_id)
    def close(self,hazard_id,actor_id,closure_reference):
        h=self._get(hazard_id)
        if h["status"]!="accepted": raise SafetyError("only an accepted hazard can be closed")
        if not h["risk_decision"] or not h["risk_decision"].get("expires_at"): raise SafetyError("risk decision expiry is missing")
        h["status"]="closed"; h["closure_reference"]=required(closure_reference,"closure_reference",512); h["updated_at"]=stamp()
        self._event(hazard_id,"hazard_closed",actor_id,{"closure_reference":closure_reference}); return self.get(hazard_id)
    def _control(self,h,cid):
        for c in h["controls"]:
            if c["control_id"]==cid:return c
        raise SafetyError("control not found")
    def get(self,hazard_id):
        h=self._get(hazard_id)
        return {**h,"controls":[dict(c) for c in h["controls"]],"linked_requirements":list(h["linked_requirements"]),"initial_risk":dict(h["initial_risk"]) if h["initial_risk"] else None,"residual_risk":dict(h["residual_risk"]) if h["residual_risk"] else None,"risk_decision":dict(h["risk_decision"]) if h["risk_decision"] else None}
    def audit(self,hazard_id): self._get(hazard_id); return [dict(e) for e in self.events if e["hazard_id"]==hazard_id]
    def verify_audit_chain(self):
        previous="0"*64
        for event in self.events:
            body={k:v for k,v in event.items() if k!="event_hash"}
            expected=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
            if event["previous_hash"]!=previous or event["event_hash"]!=expected:return False
            previous=event["event_hash"]
        return True
