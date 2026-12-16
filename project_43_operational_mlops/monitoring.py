"""Population Stability Index and simple input-range monitoring."""
from __future__ import annotations
import math
from .data import FEATURES

def population_stability_index(reference: list[float], current: list[float], bins: int=10) -> float:
    if not reference or not current or bins < 2: raise ValueError("non-empty samples and at least two bins required")
    ordered=sorted(reference)
    cuts=[ordered[min(len(ordered)-1, int(len(ordered)*i/bins))] for i in range(1,bins)]
    def counts(values):
        out=[0]*bins
        for value in values:
            idx=0
            while idx < len(cuts) and value > cuts[idx]: idx+=1
            out[min(idx,bins-1)]+=1
        return [max(c/len(values),1e-6) for c in out]
    a,b=counts(reference),counts(current)
    return sum((y-x)*math.log(y/x) for x,y in zip(a,b))

def feature_drift_report(reference_rows: list[dict], current_rows: list[dict]) -> dict:
    report={}
    for feature in FEATURES:
        ref=[float(r["features"][feature]) for r in reference_rows]
        cur=[float(r["features"][feature]) for r in current_rows]
        psi=population_stability_index(ref,cur)
        report[feature]={"psi":round(psi,6),"status":"investigate" if psi>=0.25 else ("watch" if psi>=0.10 else "stable")}
    return report
