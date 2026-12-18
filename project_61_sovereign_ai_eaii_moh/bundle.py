"""Build and verify a controlled offline deployment bundle for a local sovereign AI lab.

This tool packages only explicitly manifested files. It rejects private keys,
environment/credential files, database files and unreviewed data classifications.
SHA-256 detects accidental modification; it is not a digital signature or proof
that contents are free of sensitive data.
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import tarfile

_MANIFEST_SCHEMA="sovereign-ai-bundle.v1"
_FORBIDDEN_NAMES={".env",".env.local",".env.production","id_rsa","id_ed25519",
    "credentials.json","secrets.json","service-account.json"}
_FORBIDDEN_SUFFIXES={".pem",".key",".p12",".pfx",".kdb",".db",".sqlite",".sqlite3"}
_FORBIDDEN_CONTENT=(b"-----BEGIN PRIVATE KEY-----",b"-----BEGIN RSA PRIVATE KEY-----",
    b"-----BEGIN OPENSSH PRIVATE KEY-----",b"-----BEGIN EC PRIVATE KEY-----")
_ALLOWED_CLASSES={"synthetic","public_licensed","source_code","configuration","model_artifact","documentation"}

def _sha(path:Path)->str:
    digest=hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""):digest.update(chunk)
    return digest.hexdigest()

def _contains_forbidden_content(path:Path)->bool:
    overlap=b""
    width=max(map(len,_FORBIDDEN_CONTENT))-1
    with path.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""):
            block=overlap+chunk
            if any(marker in block for marker in _FORBIDDEN_CONTENT):return True
            overlap=block[-width:] if width else b""
    return False

def _safe_relative(value:str)->PurePosixPath:
    rel=PurePosixPath(value)
    if rel.is_absolute() or not rel.parts or any(part in {"..","."} for part in rel.parts):
        raise ValueError(f"unsafe relative path: {value}")
    if "\\" in value or "\x00" in value:raise ValueError("unsupported path separator or NUL")
    return rel

def _validate_file(source_root:Path,item:dict)->tuple[Path,PurePosixPath]:
    if not isinstance(item,dict):raise ValueError("each bundle file entry must be an object")
    for key in ("source","destination","data_classification","licence_status","purpose"):
        if not isinstance(item.get(key),str) or not item[key].strip():
            raise ValueError(f"bundle entry requires {key}")
    source_rel=_safe_relative(item["source"])
    destination=_safe_relative(item["destination"])
    root=source_root.resolve()
    candidate=root
    for part in source_rel.parts:
        candidate=candidate/part
        if candidate.is_symlink():raise ValueError("symlinked source paths are not allowed")
    resolved=candidate.resolve()
    if root not in resolved.parents:raise ValueError("source path escapes source root")
    if not resolved.is_file():raise FileNotFoundError(f"source file not found: {item['source']}")
    basename=resolved.name.lower()
    if basename in _FORBIDDEN_NAMES or resolved.suffix.lower() in _FORBIDDEN_SUFFIXES:
        raise PermissionError(f"credential, private-key or database file cannot be packaged: {basename}")
    if basename.startswith(".env") and basename!=".env.example":
        raise PermissionError("environment secret files cannot be packaged")
    classification=item["data_classification"]
    if classification not in _ALLOWED_CLASSES:raise ValueError(f"unsupported data classification: {classification}")
    if classification=="public_licensed" and item["licence_status"] not in {"approved","redistributable"}:
        raise PermissionError("public dataset/model files require approved redistribution rights")
    if classification in {"synthetic","source_code","configuration","documentation"} and item["licence_status"] not in {"approved","repository_license","original"}:
        raise PermissionError("source/config/documentation licence status is not approved")
    if classification=="model_artifact" and item["licence_status"] not in {"approved","redistributable"}:
        raise PermissionError("model artifact requires explicit redistribution approval")
    if _contains_forbidden_content(resolved):raise PermissionError("private-key material detected")
    actual=_sha(resolved)
    if item.get("sha256") and item["sha256"]!=actual:raise ValueError(f"source checksum mismatch: {item['source']}")
    return resolved,destination

def build_bundle(source_root:str,manifest_path:str,output_path:str)->dict:
    root=Path(source_root).expanduser().resolve()
    manifest_file=Path(manifest_path).expanduser().resolve()
    if not root.is_dir() or not manifest_file.is_file():raise FileNotFoundError("source root and manifest must exist")
    source_manifest=json.loads(manifest_file.read_text(encoding="utf-8"))
    if not isinstance(source_manifest,dict):raise ValueError("bundle manifest must be a JSON object")
    if source_manifest.get("schema")!=_MANIFEST_SCHEMA:raise ValueError("unsupported bundle manifest schema")
    if not isinstance(source_manifest.get("bundle_id"),str) or not source_manifest["bundle_id"].strip():
        raise ValueError("bundle_id is required")
    items=source_manifest.get("files")
    if not isinstance(items,list) or not items:raise ValueError("manifest must have a non-empty files array")
    seen=set();validated=[]
    for item in items:
        source,destination=_validate_file(root,item)
        if str(destination) in seen:raise ValueError(f"duplicate bundle destination: {destination}")
        seen.add(str(destination));validated.append((source,destination,item))
    records=[]
    for source,destination,item in sorted(validated,key=lambda x:str(x[1])):
        records.append({"path":str(destination),"sha256":_sha(source),"size_bytes":source.stat().st_size,
            "data_classification":item["data_classification"],"licence_status":item["licence_status"],
            "purpose":item["purpose"]})
    manifest={"schema":_MANIFEST_SCHEMA,"bundle_id":source_manifest["bundle_id"],
        "release":source_manifest.get("release","0.1.0"),
        "target_environment":source_manifest.get("target_environment","air_gapped_local_lab"),
        "files":records,"file_count":len(records),
        "limitations":["SHA-256 is integrity checking, not a digital signature.",
          "Allowlisting and private-key checks do not prove the absence of personal data or all secrets.",
          "Deployment requires local security, licence, data-controller and clinical-owner approval where applicable."]}
    manifest_bytes=(json.dumps(manifest,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode()
    sums=[f"{row['sha256']}  {row['path']}" for row in records]
    sums.append(f"{hashlib.sha256(manifest_bytes).hexdigest()}  bundle-manifest.json")
    output=Path(output_path).expanduser().resolve();output.parent.mkdir(parents=True,exist_ok=True)
    with tarfile.open(output,"w:gz",format=tarfile.PAX_FORMAT) as archive:
        for source,destination,item in sorted(validated,key=lambda x:str(x[1])):
            info=archive.gettarinfo(str(source),arcname=str(destination))
            info.uid=0;info.gid=0;info.uname="";info.gname="";info.mtime=0
            with source.open("rb") as stream:archive.addfile(info,stream)
        import io
        for name,data in (("bundle-manifest.json",manifest_bytes),("SHA256SUMS",("\n".join(sums)+"\n").encode())):
            info=tarfile.TarInfo(name);info.size=len(data);info.mode=0o644;info.uid=0;info.gid=0;info.mtime=0
            archive.addfile(info,io.BytesIO(data))
    return {"bundle_path":str(output),"bundle_sha256":_sha(output),
        "bundle_id":manifest["bundle_id"],"file_count":len(records),"manifest":manifest,"signed":False}

def verify_bundle(bundle_path:str)->dict:
    path=Path(bundle_path).expanduser().resolve()
    if not path.is_file():raise FileNotFoundError("bundle archive not found")
    with tarfile.open(path,"r:gz") as archive:
        members=archive.getmembers();names=set()
        for member in members:
            _safe_relative(member.name)
            if member.name in names:raise ValueError(f"duplicate archive path: {member.name}")
            names.add(member.name)
            if not member.isfile():raise ValueError("bundle may contain regular files only")
        if "bundle-manifest.json" not in names or "SHA256SUMS" not in names:
            raise ValueError("bundle manifest and checksum index are required")
        manifest_bytes=archive.extractfile("bundle-manifest.json").read()
        manifest=json.loads(manifest_bytes)
        if manifest.get("schema")!=_MANIFEST_SCHEMA:raise ValueError("unsupported embedded manifest schema")
        expected={x["path"]:x["sha256"] for x in manifest.get("files",[])}
        if names!=set(expected)|{"bundle-manifest.json","SHA256SUMS"}:
            raise ValueError("archive contents do not exactly match the manifest")
        sums={}
        for line in archive.extractfile("SHA256SUMS").read().decode().splitlines():
            try:digest,name=line.split("  ",1)
            except ValueError as exc:raise ValueError("invalid checksum index") from exc
            if name in sums:raise ValueError("duplicate checksum index entry")
            sums[name]=digest
        for name,digest in expected.items():
            stream=archive.extractfile(name)
            if stream is None:raise ValueError(f"bundle content is unreadable: {name}")
            hasher=hashlib.sha256()
            with stream:
                for chunk in iter(lambda:stream.read(1024*1024),b""):
                    hasher.update(chunk)
            actual=hasher.hexdigest()
            if actual!=digest or sums.get(name)!=digest:raise ValueError(f"bundle content checksum mismatch: {name}")
        if set(sums)!=set(expected)|{"bundle-manifest.json"}:raise ValueError("checksum index has missing or extra entries")
        if sums.get("bundle-manifest.json")!=hashlib.sha256(manifest_bytes).hexdigest():
            raise ValueError("embedded manifest checksum mismatch")
        if len(expected)!=manifest.get("file_count"):raise ValueError("manifest file_count mismatch")
    return {"valid":True,"bundle_id":manifest["bundle_id"],"file_count":len(expected),
        "bundle_sha256":_sha(path),"signature_verified":False,
        "note":"Integrity only; not a digital signature, malware scan or data-classification attestation."}
