import json
from pathlib import Path
from project_38_public_health_analytics.generate_data import generate_rows
from .engine import build_scorecard


def main():
    report = build_scorecard(generate_rows())
    path = Path("project_49_programme_performance/output/programme-scorecard.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"report": str(path), "accepted": report["accepted_observations"],
                      "indicators": len(report["indicator_scorecard"]),
                      "regions": len({x['region'] for x in report['regional_performance']})}))


if __name__ == "__main__":
    main()
