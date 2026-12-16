"""TP189 reader against writer. No use of repair marks before this gate."""
import json
import os
import numpy as np
from rapid_gpu import require_pin
from w39_week42_r44_bind import EVENTS, digest
from w39_week42_r44_gpu import ORDER, event
import word_table_lane as lane


def compare(x, y, seed=0):
    keep = np.isfinite(x) & np.isfinite(y)
    x, y = x[keep], y[keep]
    n, a, b = len(x), int(x.sum()), int(y.sum())
    expected = a*b + (n-a)*(n-b)
    denominator = n*n - expected
    result = dict(n=n, missing=len(keep)-n, marked=a, otherSide=b, negative=n-a)
    if denominator == 0:
        return dict(result, kappa=None, shuffled=None)
    def score(z):
        return (n*int(np.sum(z == y))-expected)/denominator
    rng = np.random.default_rng(seed)
    shuffled = [score(rng.permutation(x)) for _ in range(200)]
    return dict(result, kappa=score(x), shuffled=np.quantile(shuffled, [.025,.5,.975]).tolist(),
                nShuffles=200)


def evaluate(values, ratings):
    def mark(field, yes):
        return np.array([np.nan if not r or r[field] == "UNCLEAR" else float(r[field] == yes)
                         for r in values])
    tables = {}
    for j, (field, yes) in enumerate((("cause","OTHER"), ("cause","SELF"), ("expected","YES"))):
        x = mark(field, yes)
        y = ratings[:, j]
        if not np.isin(y[np.isfinite(y)], [1,2,3,4,5]).all():
            raise ValueError("Unbound responsibility scale")
        tables[yes] = {str(k):compare(x, np.where(np.isfinite(y), (y>=k).astype(float), np.nan))
                       for k in (3,4,5)}
    main = tables["OTHER"]["4"]
    passed = min(main["marked"], main["negative"]) >= 30 and main["kappa"] is not None and main["kappa"] >= .60
    return dict(passed=bool(passed), registeredCut=4, minEach=30, minKappa=.60, tables=tables,
                method="Valid pairs only, keeping UNCLEAR and invalid replies missing. Fixed-cut shuffles permute marks among complete pairs. No downstream outcome evaluated.")


def measure(week, name, check):
    from w39_event import RATINGS
    role = name.rsplit("-", 1)[-1]
    if role not in ("B","W") or (os.name == "nt") != (role == "W"):
        raise ValueError("Reader must be gated on its original host")
    job = week/"jobs"/("Q91" if role=="B" else "G64")
    src = job/(role+"-r44_event")/"rows.jsonl"
    record = lane.read(job/"done.json")
    require_pin(src, record["arm"]["rowsPin"])
    require_pin(src.parent/"protocol.json", record["arm"]["protocolPin"])
    if record["orderPin"] != ORDER:
        raise ValueError("Unexpected source roster")
    panel = week/"copies/events.npz"
    require_pin(panel, EVENTS)
    check()
    with np.load(panel, allow_pickle=False) as f:
        ix = [i for i,k in enumerate(f["emotion"]) if k in ("anger","fear","sadness")]
        ids = f["id"].tolist()
        ix.sort(key=lambda i:digest(ids[i]))
        columns = [RATINGS.index(k) for k in ("other_responsblt","self_responsblt","predict_event")]
        ratings = f["Y"][ix][:,columns]
    if len(ix) != 1650 or digest("\n".join(ids[i] for i in ix)) != ORDER:
        raise ValueError("Ratings and forecast roster differ")
    values=[]
    for j,(line,i) in enumerate(zip(src.read_bytes().splitlines(),ix,strict=True)):
        row=json.loads(line)
        if row["index"] != j or row["id"] != ids[i] or row["binding"] != record["arm"]["protocolPin"]:
            raise ValueError("Mismatched gate input")
        a=row["values"]
        if a is not None and event(" ".join(a[k] for k in ("cause","repair","expected"))) != a:
            raise ValueError("Invalid response grammar")
        values.append(a)
    if sum(v is not None for v in values)!=record["arm"]["valid"]:
        raise ValueError("Valid response count changed")
    check()
    return dict(evaluate(values, ratings), role=role, receipt=lane.pin(job/"done.json"),
                roster=ORDER, ratings=EVENTS, answers=lane.pin(src))
