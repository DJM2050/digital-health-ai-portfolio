from __future__ import annotations
import argparse
import json
from pathlib import Path
from .engine import build_executive_report, load_evidence, render_html


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the integrated synthetic executive programme intelligence pack.")
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--output-dir", type=Path, default=Path("project_50_executive_intelligence/output"))
    args = parser.parse_args()
    report = build_executive_report(load_evidence(args.root))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "executive-report.json").write_text(json.dumps(report, indent=2) + "\\n", encoding="utf-8")
    (args.output_dir / "index.html").write_text(render_html(report), encoding="utf-8")
    print(json.dumps({"status": report["overall_status"], "evidence_domains": len(report["evidence_register"]), "output_dir": str(args.output_dir)}))


if __name__ == "__main__":
    main()
