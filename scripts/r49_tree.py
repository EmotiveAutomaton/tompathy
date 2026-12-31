"""Fixed-family correction and independent OF branch decisions. No fitting or worker launches here."""
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path

MEMBERS=tuple(f"TP{i}-test" for i in range(286,291))
LIMBS=("G1A","G1B","G2A","G2B","W1","W2","B1")


def holm(raw):
    if set(raw)!=set(MEMBERS):
        raise ValueError("The family is fixed at five")
    effective={key:1. if p is None else p for key,p in raw.items()}
    if any(type(p) not in (int,float) or not isfinite(p) or not 0<=p<=1 for p in effective.values()):
        raise ValueError("Invalid probability")
    adjusted={}
    maximum=0.
    for rank,key in enumerate(sorted(MEMBERS,key=lambda k:(effective[k],k))):
        maximum=max(maximum,min(1.,(5-rank)*effective[key]))
        adjusted[key]=None if raw[key] is None else maximum
    return adjusted


def seal(rows):
    """Five final dispositions, including every missing lead. Never impute an observed effect."""
    if set(rows)!=set(MEMBERS):
        raise ValueError("Incomplete primary set")
    raw={}
    pins={}
    for unit,v in rows.items():
        p=v["p"]
        if v["status"] not in {"measured","withheld"} or (p is None)!=(v["status"]=="withheld"):
            raise ValueError("Unfinished or incoherent disposition")
        if p is None and not v.get("reason"):
            raise ValueError("Unexplained withheld lead")
        if v.get("unit")!=unit:
            raise ValueError("Mismatched primary")
        raw[unit]=p
        pins[unit]=v["receipt"]
    adjusted=holm(raw)
    return dict(identity="r49/dec30a",status="sealed",m=5,alpha=.05,raw=raw,adjusted=adjusted,
                rejections=[k for k in MEMBERS if adjusted[k] is not None and adjusted[k]<=.05],
                sourcePins=pins)


def decisions(rows,closed):
    """Group eligible children by lane. Each test has its own admission decision."""
    if seal(rows)!=closed:
        raise ValueError("Missing or stale family seal")
    a,s,c,p,t=(rows[k] for k in MEMBERS)
    tree={}
    def add(branch,lane,arms):
        tree["TP291-limb-"+branch]=dict(lane=lane,arms=arms)
    def branch(gate,win,scale,diagnose):
        if type(gate) is not bool:
            raise ValueError("Unresolved prerequisite")
        if not gate:
            return "hold"
        return scale if win is True else diagnose
    add("G1A","gpu",dict(writer=branch(a["track1"],a["frozenWin"],"scale","diagnose"),
        prosody=branch(a["track1"] and s["speechQualified"],a["frozenWin"],"inject","sensitivity")))
    add("G1B","gpu",dict(adapters=branch(a["stage0"] and a["pairBank"],a["miniWin"],"grid","bottlenecks")))
    add("G2A","gpu",dict(rooms=branch(c["mixture"] and c["roomInputs"],c["roomWin"],"synthesis","deadlock"),
        blindspot=branch(c["clarification"],c["clarifyWin"],"hidden-consequence","trigger-analysis")))
    # A failed pushback calibration cannot suppress eligible independent menus.
    disputes=sum(v.get("eligibleDisputes",0) for v,gate in
                 [(a,a["track1"]),(c,c["clarification"]),(p,p["pressure"])] if gate)
    add("G2B","gpu",dict(orders="mirrored-600" if disputes>=600 else "hold"))
    add("W1","W",dict(spans=branch(s["supportCalibration"] and s["sparseCalibration"] and s["temporalBank"],
                                  s["supportWin"],"atlas","smooth-rival")))
    add("W2","W",dict(portability=branch(s["speechQualified"] and t["projectionSafe"],t["transferWin"],
                                       "portability","domain-boundaries"),
                      diaries=branch(s["speechQualified"] and t["projectionSafe"] and t["diaries"],
                                     t["transferWin"],"couple-dynamics","dyad-check")))
    add("B1","B",dict(replay="sealed-results",bootstrap="studentized-5000" if any(
        v.get("forecasts") for v in rows.values()) else "hold"))
    assert tuple(k.rsplit("-",1)[1] for k in tree)==LIMBS
    return tree


def from_receipts(directory):
    """Read only immutable dispositions and check their source receipts before scheduling."""
    directory=Path(directory)
    rows={}
    for unit in MEMBERS:
        b=(directory/"dispositions"/(unit+".json")).read_bytes()
        v=json.loads(b)
        assert v["identity"]=="r49/dec30a" and v["unit"]==unit
        source=directory/"results"/(unit+".json")
        if sha256(source.read_bytes()).hexdigest()!=v["resultPin"]:
            raise ValueError("Source hash mismatch")
        rows[unit]=dict(v,receipt=sha256(b).hexdigest())
    return decisions(rows,json.loads((directory/"HOLM.json").read_bytes()))
