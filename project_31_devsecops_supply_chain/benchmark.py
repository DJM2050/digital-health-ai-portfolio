import json
from pathlib import Path
from .sbom import build_sbom,scan_secrets
def main():
 sbom=build_sbom("requirements.txt");findings=scan_secrets(".")
 out=Path("project_31_devsecops_supply_chain/output");out.mkdir(parents=True,exist_ok=True)
 (out/"sbom.cdx.json").write_text(json.dumps(sbom,indent=2)+"\n")
 (out/"secret-scan.json").write_text(json.dumps({"scanner":"basic-pattern-scan","findings":findings,"limitations":["not a replacement for Gitleaks, SAST or secret scanning"]},indent=2)+"\n")
 print({"components":len(sbom["components"]),"possible_secrets":len(findings)})
if __name__=="__main__":main()
