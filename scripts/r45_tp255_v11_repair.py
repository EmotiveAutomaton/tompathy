"""Partial identification only when full sources fail support. No post-selection score substitution."""
import numpy as np
import word_table_lane as lane
from r45_sources import checked,project
from r45_stats import oof,interval
from r45_lock import seed

HOST="B"
NEEDS=("TP255-support","TP255-cal")

def outcome(w,family):
    if family=="CMV":
        p=w/"cards/TP137-intake"
        assert lane.pin(p/"rows.npz")==lane.read(p/"result.json")["privateTablePin"]
        with np.load(p/"rows.npz") as z:
            return {"award":z['award'].astype(float)}
    if family.startswith("Cheng"):
        p=next(x for x in checked('cheng-sycophancy-2026') if 'study'+family[-1] in x.name)
        fields=['repair_score','trust_score','return_likelihood','response_quality']
        d={k:{} for k in fields}
        for key,*v in project(p,["study_row"]+fields):
            for name,value in zip(fields,v):
                if value.strip() not in ('','NA','NaN'):d[name][key]=float(value)
        return d
    raise ValueError("Unbound outcome")

def score(rows,folds,obs,binary,label,check):
    vals=[(f,y,g,s,x) for (k,g,s,x),f in zip(rows,folds) if np.isfinite(y:=obs.get(k,np.nan) if isinstance(obs,dict) else obs[k])]
    folds,y,g,s,x=map(np.asarray,zip(*vals))
    for col in x[:,3:].T:
        if min(len(set(g[col==z])) for z in (0,1))<11:return None
    if binary:assert set(y)=={0,1}
    else:y=(y-y.mean())/y.std()
    gain,slope=oof(x,y,folds,binary)
    clusters,ids=np.unique(g,return_inverse=True)
    a=np.bincount(ids,weights=gain)
    b=np.bincount(ids)
    rng=np.random.default_rng(seed("TP255-draw:"+label))
    order=[np.unique(ids[s==q]) for q in sorted(set(s))]
    assert sum(map(len,order))==len(a)
    draws=[]
    for _ in range(40):
        check()
        sample=np.column_stack([rng.choice(z,size=(50,len(z))) for z in order])
        draws.extend(a[sample].sum(1)/b[sample].sum(1))
    box,tail=interval(gain.mean(),np.array(draws))
    return dict(gain=float(gain.mean()),bounds=box.tolist(),p=float(tail),slope=slope,n=len(vals),clusters=len(a),strata=len(order))
def run(w,root,check):
    coverage=lane.read(root/'results/TP255-coverage.json')['result']
    assert not coverage['eligible']
    out={}
    for family,d in coverage['sources'].items():
        if not d['eligible']:
            out[family]={"held":True}
            continue
        check()
        f=root/f"support255-{family}.json"
        assert lane.pin(f)==d["pin"]
        src=lane.read(f)
        out[family]={k:score(src['rows'],src['folds'],y,family=='CMV',family,check) for k,y in outcome(w,family).items()}
    return dict(eligible=False,sources=out,reason='joint contrast lacks required mark support',draws=2000,folds=5)
