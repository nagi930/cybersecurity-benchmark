"""Calibration metrics; missing grades are reported, never treated as zero."""
def evaluate(records, grades):
    expected={r["calibration_id"]:r for r in records}
    actual={r["calibration_id"]:r for r in grades}
    if len(expected)!=len(records) or len(actual)!=len(grades) or set(actual)-set(expected):
        raise ValueError("duplicate or unknown calibration ID")
    families={}
    for r in records:
        family=r["item_family_id"]
        if family in families and families[family]!=r["split"]:
            raise ValueError("family leakage between splits")
        families[family]=r["split"]
    n=matched=criteria=tp=fp=fn=0
    absolute=0
    for key,r in expected.items():
        g=actual.get(key)
        if not g or g.get("status")!="graded":
            continue
        scores=r["expected_scores"]
        observed={c["criterion_id"]:c["score"] for c in g["detail"]["criteria"]}
        if set(scores)!=set(observed):
            raise ValueError("criterion mismatch")
        n+=1
        absolute+=abs(sum(scores.values())-sum(observed.values()))
        criteria+=len(scores)
        matched+=sum(scores[k]==observed[k] for k in scores)
        e=set(r["expected_critical_errors"])
        o=set(g["detail"]["critical_errors"])
        tp+=len(e&o)
        fp+=len(o-e)
        fn+=len(e-o)
    def ratio(x,y):
        return x/y if y else None
    return dict(expected=len(records),graded=n,coverage=ratio(n,len(records)),mae=ratio(absolute,n),criterion_agreement=ratio(matched,criteria),critical_precision=ratio(tp,tp+fp),critical_recall=ratio(tp,tp+fn),critical_tp=tp,critical_fp=fp,critical_fn=fn)
