"""Verify then safely unpack an allowlisted offline AI deployment bundle."""
from __future__ import annotations
import hashlib
import os
from pathlib import Path
import tarfile
from .bundle import _safe_relative,verify_bundle

def install_bundle(bundle_path:str,target_dir:str)->dict:
    verification=verify_bundle(bundle_path)
    if not verification["valid"]:raise ValueError("bundle verification failed")
    target=Path(target_dir).expanduser().resolve()
    if target.exists():
        if not target.is_dir():raise NotADirectoryError("target_dir must be a directory")
        if any(target.iterdir()):raise FileExistsError("installation target must be empty; no overwrite is permitted")
    else:
        target.mkdir(parents=True)
    installed=[]
    with tarfile.open(bundle_path,"r:gz") as archive:
        for member in archive.getmembers():
            if member.name in {"bundle-manifest.json","SHA256SUMS"}:continue
            rel=_safe_relative(member.name)
            destination=target.joinpath(*rel.parts)
            parent=destination.parent
            parent.mkdir(parents=True,exist_ok=True)
            current=parent
            while current!=target.parent:
                if current.is_symlink():raise ValueError("symlink encountered in installation target path")
                if current==target:break
                current=current.parent
            if destination.exists():raise FileExistsError(f"refusing to overwrite {member.name}")
            source=archive.extractfile(member)
            if source is None:raise ValueError(f"archive member cannot be read: {member.name}")
            mode=0o755 if member.mode&0o111 else 0o644
            fd=os.open(destination,os.O_WRONLY|os.O_CREAT|os.O_EXCL,mode)
            digest=hashlib.sha256()
            try:
                with os.fdopen(fd,"wb") as output:
                    while True:
                        chunk=source.read(1024*1024)
                        if not chunk:break
                        output.write(chunk);digest.update(chunk)
            except Exception:
                destination.unlink(missing_ok=True)
                raise
            installed.append({"path":member.name,"sha256":digest.hexdigest(),"mode":oct(mode)})
    return {"installed":True,"bundle_id":verification["bundle_id"],
      "installed_files":len(installed),"files":installed,
      "signature_verified":False,"production_readiness":"not_assessed"}
