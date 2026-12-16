"""Signed offline content bundles with integrity, expiry and rollback controls."""
from __future__ import annotations
import hashlib, hmac, json, re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

class BundleError(ValueError): pass

STATUSES={"approved_for_demo","review_required","withdrawn"}
ID=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
def canonical(value: Any) -> bytes:
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")
def parse_time(value: str, field: str) -> datetime:
    if not isinstance(value,str): raise BundleError(f"{field} must be an ISO-8601 timestamp")
    try: result=datetime.fromisoformat(value.replace("Z","+00:00"))
    except ValueError as exc: raise BundleError(f"{field} must be an ISO-8601 timestamp") from exc
    if result.tzinfo is None: raise BundleError(f"{field} must include a timezone")
    return result.astimezone(timezone.utc)
def version_tuple(value: str) -> tuple[int,...]:
    if not isinstance(value,str) or not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){1,2}",value):
        raise BundleError("version must be numeric major.minor or major.minor.patch")
    return tuple(int(x) for x in value.split(".")) + (0,) * (3-len(value.split(".")))
def validate_entries(entries: list[dict]) -> list[dict]:
    if not isinstance(entries,list) or not entries or len(entries)>2000: raise BundleError("entries must contain 1 to 2000 records")
    seen=set(); clean=[]
    for entry in entries:
        if not isinstance(entry,dict): raise BundleError("each entry must be an object")
        required=("content_id","language","title","body","source","review_status")
        if set(entry)!=set(required): raise BundleError("entry contains missing or unsupported fields")
        if any(not isinstance(entry.get(k),str) or not entry[k].strip() for k in required): raise BundleError("each entry requires content_id, language, title, body, source and review_status")
        if not ID.fullmatch(entry["content_id"]): raise BundleError("content_id has invalid characters or length")
        if not re.fullmatch(r"[a-z]{2,3}(?:-[A-Z]{2})?",entry["language"]): raise BundleError("language must be an explicit language code")
        if entry["review_status"] not in STATUSES: raise BundleError("unsupported review_status")
        key=(entry["content_id"],entry["language"])
        if key in seen: raise BundleError("duplicate content_id/language pair")
        seen.add(key)
        if len(entry["title"])>300 or len(entry["body"])>12000 or len(entry["source"])>1000: raise BundleError("content field exceeds size limit")
        clean.append({k:entry[k] for k in required})
    return clean

def issue_bundle(*,bundle_id: str,version: str,issued_at: str,expires_at: str,content: list[dict],key_id: str,signing_key: bytes) -> dict:
    if not isinstance(bundle_id,str) or not isinstance(key_id,str) or not ID.fullmatch(bundle_id) or not ID.fullmatch(key_id): raise BundleError("bundle_id and key_id must be safe identifiers")
    if not isinstance(signing_key,bytes) or len(signing_key)<32: raise BundleError("signing key must contain at least 32 bytes")
    version_tuple(version); issued=parse_time(issued_at,"issued_at"); expires=parse_time(expires_at,"expires_at")
    if expires<=issued: raise BundleError("expires_at must be later than issued_at")
    payload={"schema_version":"1.0","bundle_id":bundle_id,"version":version,"issued_at":issued.isoformat(),"expires_at":expires.isoformat(),"key_id":key_id,"content":validate_entries(content)}
    payload["content_sha256"]=hashlib.sha256(canonical(payload["content"])).hexdigest()
    signature=hmac.new(signing_key,canonical(payload),hashlib.sha256).hexdigest()
    return {"payload":payload,"signature":{"algorithm":"HMAC-SHA256","key_id":key_id,"value":signature}}

def verify_bundle(bundle: dict, *, keyring: dict[str,bytes], now: str, installed_version: str|None=None, allow_rollback: bool=False) -> dict:
    if not isinstance(bundle,dict) or set(bundle)!={"payload","signature"}: raise BundleError("bundle envelope is invalid")
    payload=bundle["payload"]; sig=bundle["signature"]
    if not isinstance(payload,dict) or set(payload)!={"schema_version","bundle_id","version","issued_at","expires_at","key_id","content","content_sha256"}: raise BundleError("bundle payload schema is invalid")
    if not isinstance(sig,dict) or set(sig)!={"algorithm","key_id","value"} or sig.get("algorithm")!="HMAC-SHA256": raise BundleError("signature metadata is invalid")
    if payload["schema_version"]!="1.0" or sig["key_id"]!=payload["key_id"]: raise BundleError("schema or signing key identifier mismatch")
    key=keyring.get(payload["key_id"])
    if not isinstance(key,bytes) or len(key)<32: raise BundleError("unknown or invalid signing key")
    content=validate_entries(payload["content"])
    if hashlib.sha256(canonical(content)).hexdigest()!=payload["content_sha256"]: raise BundleError("content digest mismatch")
    expected=hmac.new(key,canonical(payload),hashlib.sha256).hexdigest()
    if not isinstance(sig.get("value"),str) or not hmac.compare_digest(expected,sig["value"]): raise BundleError("signature verification failed")
    issued=parse_time(payload["issued_at"],"issued_at"); expires=parse_time(payload["expires_at"],"expires_at"); current=parse_time(now,"now")
    if expires<=issued or current<issued: raise BundleError("bundle is not yet valid or has invalid validity interval")
    if current>=expires: raise BundleError("bundle has expired")
    incoming=version_tuple(payload["version"])
    if installed_version is not None and not allow_rollback and incoming<=version_tuple(installed_version): raise BundleError("bundle version must be newer than installed version")
    return {"valid":True,"bundle_id":payload["bundle_id"],"version":payload["version"],"content_count":len(content),"key_id":payload["key_id"],"expires_at":expires.isoformat(),"content_sha256":payload["content_sha256"]}

def install_bundle(bundle: dict, *, keyring: dict[str,bytes], now: str, destination: str|Path, state_path: str|Path) -> dict:
    destination=Path(destination); state_path=Path(state_path)
    prior=None
    if state_path.exists():
        try: prior=json.loads(state_path.read_text(encoding="utf-8"))
        except (OSError,json.JSONDecodeError) as exc: raise BundleError("installed-version state is unreadable") from exc
    current_version=prior.get("version") if isinstance(prior,dict) else None
    result=verify_bundle(bundle,keyring=keyring,now=now,installed_version=current_version)
    destination.parent.mkdir(parents=True,exist_ok=True); state_path.parent.mkdir(parents=True,exist_ok=True)
    data=canonical(bundle)+b"\n"; tmp=destination.with_suffix(destination.suffix+".tmp"); tmp.write_bytes(data); tmp.replace(destination)
    state={"bundle_id":result["bundle_id"],"version":result["version"],"installed_at":parse_time(now,"now").isoformat(),"content_sha256":result["content_sha256"]}
    stmp=state_path.with_suffix(state_path.suffix+".tmp"); stmp.write_text(json.dumps(state,indent=2)+"\n",encoding="utf-8"); stmp.replace(state_path)
    return {**result,"installed":True,"destination":str(destination)}
