"""Evaluation metrics implemented without third-party dependencies."""
from __future__ import annotations

def _safe_div(a,b): return a/b if b else 0.0

def classification_metrics(y_true: list[int], probs: list[float], threshold: float=0.5) -> dict:
    if len(y_true) != len(probs) or not y_true: raise ValueError("labels and probabilities must be non-empty and aligned")
    pred=[int(p>=threshold) for p in probs]
    tp=sum(y==1 and p==1 for y,p in zip(y_true,pred)); tn=sum(y==0 and p==0 for y,p in zip(y_true,pred))
    fp=sum(y==0 and p==1 for y,p in zip(y_true,pred)); fn=sum(y==1 and p==0 for y,p in zip(y_true,pred))
    pairs=sorted(zip(probs,y_true), reverse=True)
    positives=sum(y_true); negatives=len(y_true)-positives
    auc=0.0
    if positives and negatives:
        rank_sum=sum(rank for rank,(_,y) in enumerate(sorted(zip(probs,y_true)),1) if y==1)
        auc=(rank_sum-positives*(positives+1)/2)/(positives*negatives)
    brier=sum((p-y)**2 for p,y in zip(probs,y_true))/len(y_true)
    precision=_safe_div(tp,tp+fp); recall=_safe_div(tp,tp+fn)
    ap=0.0; seen=0; hit=0
    for _,y in pairs:
        seen+=1
        if y: hit+=1; ap += hit/seen
    ap=_safe_div(ap,positives)
    return {"n":len(y_true),"positive_rate":positives/len(y_true),"threshold":threshold,"confusion_matrix":{"tn":tn,"fp":fp,"fn":fn,"tp":tp},"accuracy":(tp+tn)/len(y_true),"precision":precision,"recall":recall,"f1":_safe_div(2*precision*recall,precision+recall),"roc_auc":auc if positives and negatives else None,"average_precision":ap,"brier_score":brier}

def subgroup_metrics(rows: list[dict], y_true: list[int], probs: list[float], threshold: float=0.5) -> dict:
    output={}
    for field in ("region","facility_type"):
        output[field]={}
        for group in sorted({r[field] for r in rows}):
            idx=[i for i,r in enumerate(rows) if r[field]==group]
            m=classification_metrics([y_true[i] for i in idx],[probs[i] for i in idx],threshold)
            output[field][group]={"n":m["n"],"positive_rate":m["positive_rate"],"recall":m["recall"],"false_positive_rate":_safe_div(m["confusion_matrix"]["fp"],m["confusion_matrix"]["fp"]+m["confusion_matrix"]["tn"])}
    return output
