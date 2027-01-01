"""Constructed support and tonic tests in given coordinates, before discovery."""
import hashlib
from pathlib import Path

import numpy as np
from scipy.linalg import helmert
from scipy.special import softmax
from scipy.stats import t

from cones.support import qualify
from r50_lock import seed
import word_table_lane as lane


def control(i,k,kind,*,assess=qualify):
    rng=np.random.default_rng(seed(f"TP292:coords:{i}:{k}:{kind}"))
    n=1728
    if kind=="chord":
        # Use a random set of compatible pairs, with no assumed ordering or degree.
        pairs=np.column_stack(np.triu_indices(k,1))
        edges=pairs[rng.choice(len(pairs),k,replace=False)]
        p=rng.normal(0,.18,(n,k))
        row=np.arange(n)
        p[row,rng.integers(0,k,n)]+=5.4
        chord=row[rng.uniform(size=n)<.32]
        left,right=edges[rng.integers(0,k,len(chord))].T
        p[chord]=rng.normal(0,.18,(len(chord),k))
        p[chord,left]+=5.3
        p[chord,right]+=5.1
    else:
        h=helmert(k)
        r=k-1 if kind=="full" else 4
        axes=np.linalg.qr(rng.normal(size=(k-1,r)))[0]
        factors=rng.normal(size=(n,r))*rng.uniform(.65,1.65,r)
        p=(factors@axes.T+rng.normal(0,.43,(n,k-1)))@h
    x=softmax(p,axis=1)
    hit,gaps=assess(x[:1152],x[1152:],rng)
    return dict(hit=hit,gaps=gaps.tolist())


def tonic(i,plant):
    rng=np.random.default_rng(seed(f"TP292:rest:{i}"))
    # Independent labelled calibration bursts orient the reference, never the lulls.
    basis=np.linalg.qr(rng.normal(size=(16,10)))[0]
    anchor=basis[:,0]
    direction=(anchor+rng.normal(0,.4,(42,16))).mean(0)
    direction/=np.linalg.norm(direction)
    origin=rng.normal(0,.18,(48,16))
    rest=origin+rng.normal(0,.19,(48,16))+.33*plant*anchor
    lull=origin+rng.normal(0,.19,(48,16))
    d=rest-lull
    evidence=np.stack([(rest-origin)@direction,d@direction],axis=1)
    lower=evidence.mean(0)-t.ppf(.975,47)*evidence.std(0,ddof=1)/np.sqrt(48)
    # Orthogonal rival direction learned on different speakers.
    other=d[:24].mean(0)
    other-=direction*(other@direction)
    other/=np.linalg.norm(other)
    shift=d[24:].mean(0)
    return dict(hit=bool(min(lower)>0 and shift@direction>abs(shift@other)),
                bounds=lower.tolist(),direction=float(shift@direction),orthogonal=float(shift@other))


def compute(root,unit,check):
    assert unit in ("TP292-cal","TP292-cal-tonic")
    directory=root/"controls"/unit
    directory.mkdir(exist_ok=True,parents=True)
    seal=lane.pin(Path(__file__))
    chain=hashlib.sha256()
    table=[]
    for i in range(200):
        check()
        p=directory/f"{i:03}.json"
        if not p.exists():
            if unit=="TP292-cal":
                row={str(k):{mode:control(i,k,mode) for mode in ("full","smooth4","chord")} for k in (10,13)}
            else:
                row={"tonic":{mode:tonic(i,int(mode=="off")) for mode in ("zero","off")}}
            lane.write(p,dict(i=i,operator=seal,row=row))
        item=lane.read(p)
        assert item["operator"]==seal and item["i"]==i
        table.append(item["row"])
        chain.update(bytes.fromhex(lane.pin(p)))
        if i%10==9:
            lane.write(Path(__file__).parent.parent/"progress.json",dict(unit=unit,done=i+1,total=200))
    counts={k:{key:sum(int(r[k][key]["hit"]) for r in table) for key in template}
            for k,template in table[0].items()}
    if unit=="TP292-cal":
        passed=all(v["chord"]>=185 and max(v["full"],v["smooth4"])<=10 and v["full"]+v["smooth4"]<=18
                   for v in counts.values())
    else:
        passed=counts["tonic"]["zero"]<=10 and counts["tonic"]["off"]>=185
    return dict(perCell=200,counts=counts,passed=passed,chain=chain.hexdigest(),discovery=False)
