"""Synthetic device trust and secure session lifecycle reference service."""
from __future__ import annotations
from datetime import datetime, timezone, timedelta
import hashlib, re, secrets

THUMBPRINT = re.compile(r"^[a-f0-9]{64}$")
PLATFORMS = {"android", "ios"}
class TrustError(ValueError): pass

def utcnow(): return datetime.now(timezone.utc)
def parse_time(value):
    if isinstance(value, datetime):
        result=value
    elif isinstance(value,str):
        try: result=datetime.fromisoformat(value.replace("Z","+00:00"))
        except ValueError as exc: raise TrustError("timestamp must be ISO-8601") from exc
    else: raise TrustError("timestamp must be ISO-8601")
    if result.tzinfo is None: raise TrustError("timestamp must include timezone")
    return result.astimezone(timezone.utc)
def digest(token): return hashlib.sha256(token.encode("utf-8")).hexdigest()

class DeviceTrustService:
    """In-memory reference implementation; persistence and real attestation are adapters."""
    def __init__(self, session_minutes=30, refresh_days=14):
        self.devices={}; self.sessions={}; self.session_minutes=session_minutes; self.refresh_days=refresh_days
        self.used_refresh=set()
    def enroll(self, device_id, actor_id, platform, key_thumbprint, app_version):
        for name,value in (("device_id",device_id),("actor_id",actor_id),("app_version",app_version)):
            if not isinstance(value,str) or not value.strip() or len(value)>128: raise TrustError(f"{name} is required")
        if platform not in PLATFORMS: raise TrustError("unsupported platform")
        if not isinstance(key_thumbprint,str) or not THUMBPRINT.fullmatch(key_thumbprint): raise TrustError("key_thumbprint must be a lowercase SHA-256 hex thumbprint")
        if device_id in self.devices and self.devices[device_id]["status"]!="revoked": raise TrustError("device already enrolled")
        self.devices[device_id]={"device_id":device_id,"actor_id":actor_id,"platform":platform,"key_thumbprint":key_thumbprint,"app_version":app_version,"status":"pending","enrolled_at":utcnow().isoformat(),"attestation_ref":None}
        return self.public_device(device_id)
    def record_attestation(self, device_id, verifier_id, assertion_ref, signature_valid):
        """Internal verifier adapter seam; never expose this method to an untrusted client."""
        d=self._device(device_id)
        if not verifier_id or not assertion_ref: raise TrustError("verifier identity and assertion reference required")
        if signature_valid is not True:
            d["status"]="blocked"; raise TrustError("attestation verification failed")
        if d["status"] in {"lost","revoked"}: raise TrustError("device is not eligible for attestation")
        d["status"]="trusted"; d["attestation_ref"]=assertion_ref; d["attested_by"]=verifier_id
        return self.public_device(device_id)
    def issue_session(self, device_id, actor_id, key_thumbprint, now=None):
        d=self._device(device_id); now=parse_time(now or utcnow())
        if d["status"]!="trusted": raise TrustError("device is not trusted")
        if d["actor_id"]!=actor_id or d["key_thumbprint"]!=key_thumbprint: raise TrustError("device binding mismatch")
        access=secrets.token_urlsafe(32); refresh=secrets.token_urlsafe(48); sid=secrets.token_urlsafe(18)
        self.sessions[sid]={"session_id":sid,"device_id":device_id,"actor_id":actor_id,"access_digest":digest(access),"refresh_digest":digest(refresh),"previous_refresh":[],"status":"active","created_at":now.isoformat(),"access_expires_at":(now+timedelta(minutes=self.session_minutes)).isoformat(),"refresh_expires_at":(now+timedelta(days=self.refresh_days)).isoformat()}
        return {"session_id":sid,"access_token":access,"refresh_token":refresh,"access_expires_at":self.sessions[sid]["access_expires_at"],"refresh_expires_at":self.sessions[sid]["refresh_expires_at"],"token_type":"Bearer"}
    def refresh(self, session_id, refresh_token, device_id, key_thumbprint, now=None):
        s=self._session(session_id); now=parse_time(now or utcnow()); token_digest=digest(refresh_token)
        if s["status"]!="active": raise TrustError("session is not active")
        d=self._device(s["device_id"])
        if device_id!=s["device_id"] or key_thumbprint!=d["key_thumbprint"] or d["status"]!="trusted": raise TrustError("device binding mismatch")
        if token_digest in s["previous_refresh"] or token_digest in self.used_refresh:
            s["status"]="revoked"; s["revoked_reason"]="refresh_token_reuse"; raise TrustError("refresh token reuse detected; session revoked")
        if token_digest!=s["refresh_digest"]: raise TrustError("invalid refresh token")
        if now>=parse_time(s["refresh_expires_at"]): s["status"]="expired"; raise TrustError("refresh token expired")
        s["previous_refresh"].append(token_digest); self.used_refresh.add(token_digest)
        access=secrets.token_urlsafe(32); refresh=secrets.token_urlsafe(48)
        s["access_digest"]=digest(access); s["refresh_digest"]=digest(refresh)
        s["access_expires_at"]=(now+timedelta(minutes=self.session_minutes)).isoformat()
        s["refresh_expires_at"]=(now+timedelta(days=self.refresh_days)).isoformat()
        return {"session_id":session_id,"access_token":access,"refresh_token":refresh,"access_expires_at":s["access_expires_at"],"refresh_expires_at":s["refresh_expires_at"],"token_type":"Bearer"}
    def logout(self, session_id):
        s=self._session(session_id)
        if s["status"]=="active": s["status"]="revoked"; s["revoked_reason"]="user_logout"
        return {"session_id":session_id,"status":s["status"]}
    def mark_lost(self, device_id, actor_id, reason_code):
        d=self._device(device_id)
        if d["actor_id"]!=actor_id: raise TrustError("actor does not own device")
        if not isinstance(reason_code,str) or not reason_code.strip() or len(reason_code)>64: raise TrustError("reason_code is required")
        d["status"]="lost"; d["lost_reason_code"]=reason_code
        revoked=0
        for s in self.sessions.values():
            if s["device_id"]==device_id and s["status"]=="active":
                s["status"]="revoked"; s["revoked_reason"]="device_reported_lost"; revoked+=1
        return {"device_id":device_id,"status":"lost","sessions_revoked":revoked}
    def rotate_key(self, device_id, actor_id, old_key_proof_valid, new_thumbprint):
        d=self._device(device_id)
        if d["actor_id"]!=actor_id or old_key_proof_valid is not True: raise TrustError("valid owner proof required")
        if not isinstance(new_thumbprint,str) or not THUMBPRINT.fullmatch(new_thumbprint): raise TrustError("new thumbprint must be lowercase SHA-256 hex")
        d["key_thumbprint"]=new_thumbprint; d["status"]="pending"; d["attestation_ref"]=None
        revoked=0
        for s in self.sessions.values():
            if s["device_id"]==device_id and s["status"]=="active": s["status"]="revoked"; s["revoked_reason"]="device_key_rotated"; revoked+=1
        return {"device_id":device_id,"status":"pending","sessions_revoked":revoked}
    def public_device(self, device_id):
        d=self._device(device_id)
        return {k:v for k,v in d.items() if k!="key_thumbprint"}
    def public_session(self, session_id):
        s=self._session(session_id)
        return {k:v for k,v in s.items() if k not in {"access_digest","refresh_digest","previous_refresh"}}
    def _device(self, device_id):
        if device_id not in self.devices: raise TrustError("device not found")
        return self.devices[device_id]
    def _session(self, session_id):
        if session_id not in self.sessions: raise TrustError("session not found")
        return self.sessions[session_id]
