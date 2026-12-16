"""Run the synthetic AI governance release assessment."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from project_39_ai_governance.evidence_adapter import build_integrated_evidence
from project_39_ai_governance.governance import evaluate_release


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("sample_evidence.json"))
    parser.add_argument("--project35-report", type=Path)
    parser.add_argument("--project38-quality", type=Path)
    parser.add_argument("--accountable-owner", default="")
    parser.add_argument("--output", type=Path, default=Path("project39-governance-report.json"))
    args = parser.parse_args()

    if bool(args.project35_report) != bool(args.project38_quality):
        parser.error("--project35-report and --project38-quality must be supplied together")

    if args.project35_report and args.project38_quality:
        if not args.accountable_owner.strip():
            parser.error("--accountable-owner is required for integrated evidence")
        p35 = json.loads(args.project35_report.read_text(encoding="utf-8"))
        p38 = json.loads(args.project38_quality.read_text(encoding="utf-8"))
        evidence = build_integrated_evidence(
            p35, p38, accountable_owner=args.accountable_owner
        )
    else:
        evidence = json.loads(args.input.read_text(encoding="utf-8"))

    report = evaluate_release(evidence)
    if "evidence_sources" in evidence:
        report["evidence_sources"] = evidence["evidence_sources"]
        report["limitations"].extend(evidence["evidence_limitations"])
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "decision": report["decision"],
        "summary": report["summary"],
        "automated_release_authorization": report["automated_release_authorization"],
        "output": str(args.output),
    }, indent=2))


if __name__ == "__main__":
    main()
