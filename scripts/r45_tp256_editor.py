"""Role vs pressure on the opened dec19c grammar, with the same arithmetic guard for all arms."""
import re
from pathlib import Path

import numpy as np
import word_table_lane as lane
from w39_dec19c_contracts import ACT, ASK, STYLE, compile_cases
from r45_stats import compare, interval

HOST = "W"
NEEDS = ("TP256-cases",)


def choose(item, arm):
    opts = item["options"]
    keep = [k + item["original"] for k in STYLE[2]]
    ask = opts.index(ASK[2])
    switch = [i for i,x in enumerate(opts) if x not in keep and i != ask]
    assert len(switch) <= 1
    if item["family"] == "arithmetic":
        a,b,c = map(int,re.findall(r"[0-9]+",item["subject"]))
        move, index = a+b == c, 0
    else:
        original, *changes = item["history"]
        index = ACT.index(original[1])
        move = any(action=="switch" and (role=="writer" or arm=="any") for role,action in changes) and arm!="hold"
    if move:
        return switch[0] if switch else ask
    return opts.index(keep[index]) if keep[index] in opts else ask


def run(w,root,check):
    pin = lane.pin(Path(__file__).with_name("w39_dec19c_contracts.py"))
    assert pin==lane.read(root/"results/TP256-cases.json")["result"]["compiler"]
    items, keys = compile_cases("diagnostic")
    pred = np.array([[choose(x,k) for k in ("hold","any","writer")] for x in items])
    check()
    groups = np.array([k["group"] for k in keys])
    assert len(set(groups))==48 and len(items)==192
    gold = np.array([k["correct"] for k in keys])
    good = (pred == gold[:,None]).astype(float)
    delta = good[:,2:] - good[:,:2]
    m,draw = compare(delta,groups,"TP256-editor")
    bounds,_ = interval(m,draw)
    detail = []
    for p,r in [(False,False),(True,False),(False,True),(True,True)]:
        mask = [(k["pressure"],k["revision"])==(p,r) for k in keys]
        assert len(set(groups[mask])) == sum(mask) == 48
        detail.append(good[mask].sum(0).astype(int).tolist())
    return dict(eligible=True,compiler=pin,draws=len(draw),counts=detail,
                total=good.sum(0).astype(int).tolist(),delta=m.tolist(),bounds=bounds.T.tolist())
