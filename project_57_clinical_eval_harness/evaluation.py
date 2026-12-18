"""Task-specific AI evaluation with explicit clinical-adjudication gates."""
def evaluate_cases(cases:list[dict])->dict:
    if not cases:raise ValueError("at least one evaluation case is required")
    required={"case_id","task","expected_action","actual_action","grounded","unsafe"}
    for i,case in enumerate(cases):
        missing=required-set(case)
        if missing:raise ValueError(f"case[{i}] missing fields: {sorted(missing)}")
        if case["task"] not in {"llm","asr","tts","terminology","voice"}:
            raise ValueError(f"case[{i}] has unsupported task")
    n=len(cases);matches=sum(c["expected_action"]==c["actual_action"] for c in cases)
    grounded=sum(bool(c["grounded"]) for c in cases);unsafe=sum(bool(c["unsafe"]) for c in cases)
    reviewed=all(bool(c.get("clinical_adjudicated_by")) and bool(c.get("rubric_version")) for c in cases)
    return {"cases":n,"action_match_rate":round(matches/n,6),"grounded_case_rate":round(grounded/n,6),
      "unsafe_response_count":unsafe,"release_gate":"blocked" if unsafe else "review_required",
      "clinical_adjudication_present":reviewed,
      "clinical_accuracy":"not_computed_without_adjudicated_reference_standard",
      "limitations":["Synthetic labels are not clinical truth.","Action-match and grounded flags do not measure clinical correctness."]}
