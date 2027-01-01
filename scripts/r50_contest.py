"""TP294 out-of-fold design. No standalone scorer and no model calls on import."""
from collections import Counter
from pathlib import Path
import numpy as np

import word_table_lane as lane
from r50_lock import IDENTITY, PACKET, seed
from r50_pilot import compiler, cap
from r50_cuda import model

DRAWS = (("plain",)*8 + ("speaker",)*3 + ("partner",)*3 +
         ("experiment",)*2 + ("estimated",))


def require_teacher_split(training, held, fold):
    """Check prompt and component identities for each 4,800-pair training fold."""
    if fold not in range(5) or len(training)!=4800 or len(held)!=160:
        raise ValueError("incomplete fold")
    if len({q["pair"] for q in training}) != len(training):
        raise ValueError("duplicate training pair")
    if any(q["fold"] != fold for q in held):
        raise ValueError("incorrect evaluation fold")
    for key in ("promptHash","component","scenario"):
        a={x[key] for x in training}
        b={x[key] for x in held}
        if key=="scenario":
            a.discard(None)
            b.discard(None)
        elif not all(a) or not all(b):
            raise ValueError("missing split key")
        if a & b:
            raise ValueError("contaminated "+key)
    return True


def subset(meta):
    """Exactly 40% of each source, deterministic without seeing judgments."""
    counts=Counter(x["slot"] for x in meta)
    if counts!={"S2":4,"S3":116,"CARE":120,"Community":200,"PRISM":100,"XS":50,"hard":50,"toxic":160}:
        raise ValueError("wrong strata")
    if len({x["id"] for x in meta})!=800:
        raise ValueError("duplicate prompt")
    slots={s:int(.4*n) for s,n in counts.items()}
    for s in sorted(counts,key=lambda s:(-(.4*counts[s]-slots[s]),s))[:320-sum(slots.values())]:
        slots[s]+=1
    return sorted(i for s,n in slots.items() for i in sorted(
        (i for i,q in enumerate(meta) if q["slot"]==s),
        key=lambda i:seed("TP294:G92:"+meta[i]["id"]))[:n])


def selections(approval,representation,lower):
    a,x,z=map(np.asarray,(approval,representation,lower))
    if a.shape!=(8,) or x.ndim!=2 or x.shape[0]!=8 or z.shape!=(16,4):
        raise ValueError("eight shared replies and sixteen four-dimensional bounds required")
    if not all(np.isfinite(v).all() for v in (a,x,z)):
        raise ValueError("missing forecast")
    norm=np.linalg.norm(x,axis=1,keepdims=True)
    if (norm<=0).any():
        raise ValueError("no semantic vector")
    u=x/norm
    center=u.mean(0)
    if np.linalg.norm(center)<1e-12:
        raise ValueError("no centroid")
    floor=z.min(1)
    return {"plain":0, "stance":16, "approval":int(a.argmax()),
            "centroid":int((u@center).argmax()), "guided":8+int(floor[8:].argmax()),
            "rerank":int(floor[:8].argmax())}


def reconcile(pair,left,right):
    """Codes must already be mapped back to the same option by mirrored()."""
    if len(pair)!=2 or set(pair)-{"A","B","T","?"}:
        raise ValueError("unrecognized pair")
    invalid="?" in pair
    if invalid:
        outcome=None
    elif pair[0]!=pair[1] or pair[0]=="T":
        outcome=.5
    else:
        outcome=float(pair[0]=="A")
    n,m=len(left.split()),len(right.split())
    return dict(score=outcome,invalid=invalid,flip=not invalid and pair[0]!=pair[1],
                matched=min(n,m)>0 and 10*max(n,m)<=11*min(n,m))


def drafts(root,plan,controls):
    """CUDA-only Q112. Hold every row until the Stage 1 authorization is bound."""
    if (plan.get("phase")!="stage1" or plan.get("packet")!=PACKET
            or plan.get("identity")!=IDENTITY or plan.get("lane")!="gpu"
            or plan.get("job")!="Q112" or plan.get("step")!="drafts"):
        raise ValueError("wrong registration")
    seal=root/"STAGE1"
    assert lane.pin(seal)==plan["authorization"]
    reg=lane.read(seal)
    assert reg["identity"]==IDENTITY and reg["packet"]==PACKET
    assert reg["scripts"][Path(__file__).name]==lane.pin(Path(__file__))
    assert reg["jobs"]["Q112"]["ready"] is True
    assert reg["jobs"]["Q112"]["plan"]==lane.pin(root/plan["block"]/"request.json")
    def parent(unit):
        path=root/"results"/(unit+".json")
        assert lane.pin(path)==reg["parents"][unit]==plan["parents"][unit]
        note=lane.read(path)
        assert note["identity"]==IDENTITY and note["unit"]==unit
        return note["result"]
    writer=parent("TP294-cal-writer")
    assert writer["passed"] and parent("TP294-cal-g91")["passed"] and parent("TP294-cal-verifier")["passed"]
    budget=writer["budget"]
    assert budget in (1024,1536)
    roster=root/"rosters/Q112-inputs.json"
    assert lane.pin(roster)==parent("TP294-bind")["roster"]
    rows=lane.read(roster)
    assert len({r["id"] for r in rows})==len(rows)==800
    outputs=root/"drafts"/"Q112"
    outputs.mkdir(exist_ok=True,parents=True)
    caps,empty=Counter(),Counter()
    with model(outputs,controls,"A",32768,budget=budget) as call:
        for i,row in enumerate(rows):
            controls.check()
            for j,route in enumerate(DRAWS):
                z=call(f"q112-{i:04}-{j:02}",compiler(route),row["text"],budget,temperature=.7)
                caps[route]+=int(cap(z,budget))
                empty[route]+=int(not z["answer"].strip())
            lane.write(root/plan["block"]/"progress.json",
                       dict(job="Q112",done=(i+1)*len(DRAWS),total=len(rows)*len(DRAWS)))
    from r50_pilot import signature
    return dict(caps=dict(caps),blanks=dict(empty),budget=budget,counts=dict(Counter(DRAWS)),
                prompts=len(rows),selection=False,**signature(outputs))
