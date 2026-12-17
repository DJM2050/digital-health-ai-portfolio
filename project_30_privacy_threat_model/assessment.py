"""Structured synthetic-system privacy and STRIDE assessment."""
import hashlib,json
THREATS=[
 {"id":"T01","category":"Spoofing","scenario":"Compromised field-worker credentials","control":"OIDC/MFA, device-bound sessions, short-lived tokens","residual":"medium"},
 {"id":"T02","category":"Tampering","scenario":"Offline payload altered before synchronization","control":"Authenticated encryption, signatures, server-side schema and replay checks","residual":"medium"},
 {"id":"T03","category":"Repudiation","scenario":"Operator denies a workflow transition","control":"Append-only audit with trusted identity and synchronized time","residual":"medium"},
 {"id":"T04","category":"Information disclosure","scenario":"Sensitive records exposed in logs or analytics","control":"Data minimization, field allowlists, encryption and log redaction","residual":"high"},
 {"id":"T05","category":"Denial of service","scenario":"Abusive API traffic exhausts shared services","control":"Rate limits, quotas, circuit breakers and capacity monitoring","residual":"medium"},
 {"id":"T06","category":"Elevation of privilege","scenario":"Field role accesses supervisor or administrative action","control":"Server-side RBAC, least privilege and authorization tests","residual":"high"}]
def assess(data_flows,retention_days=30):
 if retention_days<0:raise ValueError("retention_days cannot be negative")
 if not data_flows:raise ValueError("at least one data flow is required")
 flows=[]
 for f in data_flows:
  if not {"name","source","destination","data_classification","purpose"}<=set(f):raise ValueError("data flow missing required fields")
  if f["data_classification"] not in {"public","internal","confidential","sensitive"}:raise ValueError("unknown classification")
  flows.append(dict(f))
 payload={"assessment":"synthetic-architecture-dpia-style","version":"1.0","data_mode":"synthetic-only","data_flows":flows,"retention_policy":{"proposed_days":retention_days,"approval_required":True},"threats":THREATS,"privacy_controls":["collect minimum fields for a stated purpose","separate identifiers from analytical data","encrypt in transit and at rest","restrict access by role and context","exclude payloads, tokens and secrets from logs","define access, correction, export and deletion procedures","document processors, hosting region and cross-border transfers","conduct incident response and breach assessment"],"open_questions":["Who is the data controller and accountable owner?","What lawful basis and notices apply in each operating jurisdiction?","Are children or other vulnerable populations in scope?","What is the approved retention and deletion schedule?","Which processors, hosting regions and cross-border transfers are authorized?","Who approves residual risk and DPIA conclusions?"],"limitations":["not legal advice or a completed statutory DPIA","risk ratings are preliminary workshop prompts","no real data or organizational environment was assessed"]}
 payload["assessment_sha256"]=hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()
 return payload
