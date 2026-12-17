"""Dependency inventory and basic secret-pattern scan; not a full SAST scanner."""
import hashlib,json,re
from pathlib import Path
SECRET_PATTERNS=[re.compile(r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"]{8,}['\"]")]
def build_sbom(requirements_path):
 components=[]
 for raw in Path(requirements_path).read_text().splitlines():
  line=raw.strip()
  if not line or line.startswith("#") or line.startswith("-"):continue
  name=re.split(r"[<>=!~;\[]",line,1)[0].strip()
  if name:components.append({"type":"library","name":name,"version_constraint":line[len(name):] or "unspecified"})
 components.sort(key=lambda x:x["name"].lower())
 doc={"bomFormat":"CycloneDX","specVersion":"1.5","version":1,"metadata":{"component":{"type":"application","name":"digital-health-ai-portfolio"}},"components":components}
 doc["metadata"]["properties"]=[{"name":"portfolio:requirements_sha256","value":hashlib.sha256(Path(requirements_path).read_bytes()).hexdigest()}]
 return doc
def scan_secrets(root,exclude_dirs=(".git",".venv","venv","node_modules")):
 findings=[]
 for p in Path(root).rglob("*"):
  if not p.is_file() or any(x in exclude_dirs for x in p.parts):continue
  if p.suffix.lower() in {".png",".jpg",".jpeg",".pdf",".apk",".zip"}:continue
  try:lines=p.read_text(encoding="utf-8").splitlines()
  except (UnicodeDecodeError,OSError):continue
  for n,line in enumerate(lines,1):
   if any(rx.search(line) for rx in SECRET_PATTERNS):
    if "replace-with-" not in line and "example-secret" not in line and "benchmark-token" not in line:
     findings.append({"path":str(p),"line":n,"rule":"possible-hardcoded-secret"})
 return findings
