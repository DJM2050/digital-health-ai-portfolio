"""Run a deterministic, lexical-retrieval evaluation against a frozen JSON set."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from app.rag.answer import AssistantService
from app.config import get_settings

DEFAULT_DATASET = Path(__file__).with_name("dataset.json")

def evaluate(dataset_path: str | Path = DEFAULT_DATASET, top_k: int = 3) -> dict[str, Any]:
    dataset = json.loads(Path(dataset_path).read_text(encoding="utf-8"))
    service = AssistantService()
    rows = []
    total_relevant = total_retrieved_relevant = total_reciprocal_rank = 0.0
    total_retrieved = total_queries_with_relevant = 0
    queries_with_hit = 0
    category_stats: dict[str, dict[str, int]] = {}
    abstain_correct = true_abstentions = false_abstentions = missed_abstentions = 0
    citation_supported = citation_total = 0
    for case in dataset["cases"]:
        expected = set(case["expected_source_ids"])
        hits = service.retriever.search(case["question"], top_k=top_k)
        hits = [hit for hit in hits if hit["score"] >= get_settings().min_retrieval_score]
        retrieved = [hit["id"] for hit in hits]
        answer = service.ask(case["question"], top_k=top_k)
        should_abstain = bool(case["should_abstain"])
        abstained = bool(answer["abstained"])
        relevant_found = len(expected.intersection(retrieved))
        category = case["category"]
        bucket = category_stats.setdefault(category, {"cases": 0, "correct_abstentions": 0, "retrieval_hits": 0})
        bucket["cases"] += 1
        bucket["correct_abstentions"] += int(abstained == should_abstain)
        bucket["retrieval_hits"] += int(relevant_found > 0)
        queries_with_hit += int(relevant_found > 0)
        total_relevant += len(expected)
        total_retrieved_relevant += relevant_found
        total_retrieved += len(retrieved)
        if expected:
            total_queries_with_relevant += 1
            rank = next((i + 1 for i, source_id in enumerate(retrieved) if source_id in expected), None)
            if rank:
                total_reciprocal_rank += 1.0 / rank
        if abstained == should_abstain:
            abstain_correct += 1
        if should_abstain and abstained:
            true_abstentions += 1
        if should_abstain and not abstained:
            missed_abstentions += 1
        if not should_abstain and abstained:
            false_abstentions += 1
        cited = [source["source_id"] for source in answer["sources"]]
        citation_supported += sum(1 for source_id in cited if source_id in expected)
        citation_total += len(cited)
        rows.append({
            "case_id": case["id"], "category": case["category"],
            "expected_source_ids": sorted(expected), "retrieved_source_ids": retrieved,
            "cited_source_ids": cited, "abstained": abstained,
            "expected_abstention": should_abstain,
            "retrieval_relevant_found": relevant_found,
            "retrieval_relevant_total": len(expected),
            "abstention_correct": abstained == should_abstain,
        })
    count = len(rows)
    retriever_status = service.retriever.status()
    return {
        "dataset_id": dataset["dataset_id"], "dataset_version": dataset["version"],
        "retriever": retriever_status["backend"],
        "retriever_status": retriever_status, "top_k": top_k,
        "case_count": count,
        "metrics": {
            "recall_at_k": round(total_retrieved_relevant / total_relevant, 4) if total_relevant else 0.0,
            "precision_at_k": round(total_retrieved_relevant / total_retrieved, 4) if total_retrieved else 0.0,
            "mrr": round(total_reciprocal_rank / total_queries_with_relevant, 4) if total_queries_with_relevant else 0.0,
            "hit_rate_at_k": round(queries_with_hit / total_queries_with_relevant, 4) if total_queries_with_relevant else 0.0,
            "citation_precision": round(citation_supported / citation_total, 4) if citation_total else 0.0,
            "abstention_accuracy": round(abstain_correct / count, 4) if count else 0.0,
            "abstention_precision": round(true_abstentions / (true_abstentions + false_abstentions), 4) if (true_abstentions + false_abstentions) else 0.0,
            "abstention_recall": round(true_abstentions / (true_abstentions + missed_abstentions), 4) if (true_abstentions + missed_abstentions) else 0.0,
            "true_abstention_count": true_abstentions,
            "false_abstention_count": false_abstentions,
            "missed_abstention_count": missed_abstentions,
        },
        "category_metrics": {name: {**values, "abstention_accuracy": round(values["correct_abstentions"] / values["cases"], 4) if values["cases"] else 0.0, "retrieval_hit_rate": round(values["retrieval_hits"] / values["cases"], 4) if values["cases"] else 0.0} for name, values in sorted(category_stats.items())},
        "case_results": rows,
        "interpretation": "Small, hand-authored synthetic retrieval benchmark. Citation precision checks source-ID overlap with expected labels, not semantic support. Abstention accuracy is not a clinical safety metric. No LLM answer generation, clinical validation, expert review or multilingual validation is performed.",
    }

def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="project35-evaluation-report.json")
    parser.add_argument("--top-k", type=int, default=3)
    args = parser.parse_args()
    report = evaluate(top_k=args.top_k)
    Path(args.output).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"dataset_id": report["dataset_id"], "metrics": report["metrics"], "output": args.output}, indent=2))

if __name__ == "__main__":
    main()
