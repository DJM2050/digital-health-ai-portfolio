from datetime import datetime, timezone
class SnapshotError(ValueError): pass
TASK={"assigned","in_progress","saved","submitted","accepted","rejected","needs_review"}
SYNC={"synced","pending","failed","never_synced"}
REF={"issued","acknowledged","received","counter_referral_sent","closed","cancelled"}
def stamp(v,name):
 if not isinstance(v,str): raise SnapshotError(f"{name} must be ISO-8601")
 try: d=datetime.fromisoformat(v.replace("Z","+00:00"))
 except ValueError as e: raise SnapshotError(f"{name} must be ISO-8601") from e
 if d.tzinfo is None: raise SnapshotError(f"{name} must include timezone")
 return d.astimezone(timezone.utc)
def req(o,k):
 v=o.get(k)
 if not isinstance(v,str) or not v.strip() or len(v)>128: raise SnapshotError(f"{k} is required")
 return v.strip()
def validate_snapshot(s):
 if not isinstance(s,dict): raise SnapshotError("snapshot must be an object")
 if set(s)-{"snapshot_id","generated_at","tasks","referrals","devices","exceptions"}: raise SnapshotError("unsupported top-level fields")
 req(s,"snapshot_id"); stamp(s.get("generated_at"),"generated_at")
 for g in ("tasks","referrals","devices","exceptions"):
  if not isinstance(s.get(g),list) or len(s[g])>5000: raise SnapshotError(f"{g} must be an array of at most 5000 records")
  if any(not isinstance(x,dict) for x in s[g]): raise SnapshotError(f"{g} entries must be objects")
 for x in s["tasks"]:
  for k in ("task_id","facility_code","region","assigned_to"): req(x,k)
  if x.get("status") not in TASK: raise SnapshotError("unsupported task status")
  stamp(x.get("updated_at"),"task.updated_at")
  if x.get("due_at") is not None: stamp(x["due_at"],"task.due_at")
 for x in s["referrals"]:
  for k in ("referral_id","source_facility","destination_facility","region"): req(x,k)
  if x.get("status") not in REF: raise SnapshotError("unsupported referral status")
  stamp(x.get("due_at"),"referral.due_at")
 for x in s["devices"]:
  for k in ("device_id","facility_code","region"): req(x,k)
  if x.get("sync_status") not in SYNC: raise SnapshotError("unsupported sync status")
  if x.get("last_sync_at") is not None: stamp(x["last_sync_at"],"device.last_sync_at")
  if type(x.get("pending_items",0)) is not int or x.get("pending_items",0)<0: raise SnapshotError("pending_items must be non-negative integer")
 for x in s["exceptions"]:
  for k in ("exception_id","facility_code","region","category","status"): req(x,k)
  if x.get("severity") not in {"low","medium","high","critical"}: raise SnapshotError("unsupported exception severity")
  if x.get("status") not in {"open","acknowledged","resolved"}: raise SnapshotError("unsupported exception status")
  stamp(x.get("raised_at"),"exception.raised_at")
 return s
def build_console(s,as_of=None,region=None,facility=None):
 validate_snapshot(s); now=stamp(as_of,"as_of") if as_of else datetime.now(timezone.utc)
 def match(x): return (not region or x.get("region")==region) and (not facility or x.get("facility_code")==facility)
 tasks=[x for x in s["tasks"] if match(x)]
 refs=[x for x in s["referrals"] if (not region or x["region"]==region) and (not facility or facility in {x["source_facility"],x["destination_facility"]})]
 devices=[x for x in s["devices"] if match(x)]; exceptions=[x for x in s["exceptions"] if match(x)]
 open_tasks=[x for x in tasks if x["status"]!="accepted"]
 overdue=[x for x in open_tasks if x.get("due_at") and stamp(x["due_at"],"due_at")<now]
 open_refs=[x for x in refs if x["status"] not in {"closed","cancelled"}]
 overdue_refs=[x for x in open_refs if stamp(x["due_at"],"due_at")<now]
 active=[x for x in exceptions if x["status"]!="resolved"]; workload={}
 for x in tasks:
  w=x["assigned_to"]; row=workload.setdefault(w,{"assigned_to":w,"task_count":0,"open_count":0,"overdue_count":0})
  row["task_count"]+=1; row["open_count"]+=int(x["status"]!="accepted"); row["overdue_count"]+=int(x in overdue)
 sync={state:sum(d["sync_status"]==state for d in devices) for state in sorted(SYNC)}
 return {"snapshot_id":s["snapshot_id"],"generated_at":s["generated_at"],"as_of":now.isoformat(),"filters":{"region":region,"facility":facility},"data_mode":"synthetic-only",
 "summary":{"tasks_total":len(tasks),"tasks_open":len(open_tasks),"tasks_overdue":len(overdue),"referrals_open":len(open_refs),"referrals_overdue":len(overdue_refs),"devices_total":len(devices),"sync_status_counts":sync,"pending_sync_items":sum(d.get("pending_items",0) for d in devices),"exceptions_open":len(active),"exceptions_high_or_critical":sum(x["severity"] in {"high","critical"} for x in active)},
 "worker_workload":sorted(workload.values(),key=lambda x:(-x["overdue_count"],-x["open_count"],x["assigned_to"])),
 "overdue_tasks":[{k:x.get(k) for k in ("task_id","facility_code","assigned_to","due_at","status")} for x in overdue],
 "overdue_referrals":[{k:x.get(k) for k in ("referral_id","source_facility","destination_facility","due_at","status")} for x in overdue_refs],
 "sync_attention":[{k:x.get(k) for k in ("device_id","facility_code","sync_status","pending_items","last_sync_at")} for x in devices if x["sync_status"]!="synced" or x.get("pending_items",0)>0],
 "exceptions":[{k:x.get(k) for k in ("exception_id","facility_code","category","severity","status","raised_at")} for x in active],
 "interpretation":{"overdue_rule":"due_at earlier than as_of; terminal records excluded","sync_rule":"reported metadata only; no live connectivity probe","clinical_boundary":"operational coordination only; no clinical triage or recommendation"}}
