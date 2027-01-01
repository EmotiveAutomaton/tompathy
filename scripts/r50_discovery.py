"""Blinded TP292-cal component. Use 90 candidates before seeing the test panel."""
from collections import Counter
import hashlib
from pathlib import Path

import numpy as np
from scipy.linalg import helmert
from scipy.special import softmax
from cones.support import qualify
from r50_lock import seed
from r50_search import search
import word_table_lane as lane


def world(i,k,kind,check,*,retain=None,assess=qualify):
    rng=np.random.default_rng(seed(f"R50-discovery:{i}:{k}:{kind}"))
    rotation=np.linalg.qr(rng.normal(size=(20,20)))[0]
    graph=np.column_stack(np.triu_indices(k,1))
    pairs=graph[rng.choice(len(graph),k,replace=False)]
    h=helmert(k)
    u=np.linalg.qr(rng.normal(size=(k-1,4)))[0]
    def speakers(n):
        count=n*48
        person=np.repeat(np.arange(n),48)
        stimuli=rng.normal(0,.12,(5,k-1))[rng.integers(0,5,count)]
        nuisance=rng.normal(0,.1,(n,k-1))[person]+stimuli
        noise=rng.normal(size=(count,k-1))
        if kind=="full":
            z=noise
        elif kind=="smooth4":
            z=rng.normal(size=(count,4))@u.T+.42*noise
        elif kind=="chord":
            peaks=np.zeros((count,k))
            main=rng.integers(k,size=count)
            chord=rng.uniform(size=count)<.32
            left,right=pairs[rng.integers(k,size=int(chord.sum()))].T
            main[chord]=left
            peaks[np.arange(count),main]=5.4
            peaks[chord,right]=5.1
            # Give single rays and two-direction chords the same source power.
            # Otherwise a 32% chord prevalence saturates the top 30% of radii.
            peaks*=5.4/np.linalg.norm(peaks,axis=1,keepdims=True)
            z=peaks@h.T+.18*noise
        else:
            raise ValueError(kind)
        return np.column_stack((z+nuisance,rng.normal(0,.12,(count,21-k))))@rotation,person
    train,part=speakers(24)
    tune,_=speakers(8)
    test,_=speakers(12)
    burst=np.linalg.norm(train,axis=1)+rng.normal(0,.25,len(train))
    best,mu,sd,grid=search(train,part,burst,tune,rng,check,retain=retain)
    if best is None:
        return dict(grid=grid,hit=False,selected=0,operator="none")
    skill,operator,rays=best
    def transform(x):
        return softmax(((x-mu)/sd)@rays.T,axis=1)
    hit,gaps=assess(transform(train),transform(test),rng)
    return dict(grid=grid,skill=skill,hit=hit,selected=len(rays),operator=operator,gaps=gaps.tolist())


def calibrate(root,check):
    block=Path(__file__).resolve().parent.parent
    folder=root/"controls/TP292-learned"
    folder.mkdir(parents=True,exist_ok=True)
    parent=root/"results/TP292-cal.json"
    assert lane.read(parent)["result"]["passed"]
    inputs=lane.read(block/"plan.json")["scripts"]
    op=hashlib.sha256("".join(inputs[k] for k in ("r49_rays.py","r50_search.py",
          "r50_discovery.py","cones/support.py","r50_lock.py")).encode()).hexdigest()
    rows=[]
    chain=hashlib.sha256()
    for i in range(200):
        for k in (10,13):
            for kind in ("full","smooth4","chord"):
                f=folder/f"{i:03}-{k}-{kind}.json"
                if not f.exists():
                    result=world(i,k,kind,check)
                    lane.write(f,dict(i=i,k=k,kind=kind,op=op,result=result))
                saved=lane.read(f)
                assert (saved["i"],saved["k"],saved["kind"],saved["op"])==(i,k,kind,op)
                v=saved["result"]
                assert len(v["grid"])==90
                rows.append((k,kind,v["selected"],v["operator"],v["hit"]))
                chain.update(bytes.fromhex(lane.pin(f)))
                lane.write(block/"progress.json",dict(unit="TP292-cal",step="blinded search",
                           done=len(rows),total=1200))
    counts={}
    for k in (10,13):
        counts[str(k)]={t:sum(int(r[4]) for r in rows if r[:2]==(k,t)) for t in ("full","smooth4","chord")}
        counts[str(k)]["selectedK"]=dict(Counter(str(r[2]) for r in rows if r[:2]==(k,"chord")))
    passed=all(v["chord"]>=185 and max(v["full"],v["smooth4"])<=10 and v["full"]+v["smooth4"]<=18
               for v in counts.values())
    return dict(counts=counts,chain=chain.hexdigest(),operator=op,passed=passed,
                selected=dict(Counter(r[3] for r in rows)),source=lane.pin(parent),
                original=lane.read(parent)["result"],discovery=True)
