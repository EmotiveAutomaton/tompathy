"""TP285: Verify every predecessor batch, then encode only unrepresented strings."""
import json
from pathlib import Path

import numpy as np
import r46_features as features
import r48_cpu as cpu
import word_table_lane as lane
from r48_open import bank
from r48_reaction import exact, report
from r48_lock import seed
from scipy.special import logsumexp


def component(root,plan,check):
    w=root.parents[1]/"week-20261129"
    ref=lane.read(root/"results/TP285-bind.json")["result"]
    assert not ref["d4"] and ref["count"]==24000 and ref["weight"]<=.15
    assert lane.pin(root/"history48.npz")==ref["digest"]
    words,ix,cache,heads,pins=bank(root,plan,check)
    with np.load(root/"history48.npz",allow_pickle=False) as z:
        idx=z["selected"]
        chosen=ix[idx]
        prev=ix[idx-1]
        assert np.array_equal(prev[:,0],chosen[:,0])
        assert np.array_equal(prev[:,2]+1,chosen[:,2])
        assert np.all(chosen[:,9]>=0)
        extra=np.unique(prev[:,3])
        required=np.union1d(z["required"],extra)
        weights=z["weights"]
    assert len(cache)==47091 and len(heads)==14451
    dest=root/"glass"/"capped"
    dest.mkdir(exist_ok=True,parents=True)
    # Divide long text inputs into independent durable parts. Each index occurs only once.
    order=sorted(required,key=lambda i:(len(words[i]),int(i)))
    rows=np.empty((len(order),38),dtype=float)
    log=[]
    for j in range(0,len(order),8192):
        check()
        chunk=order[j:j+8192]
        stage=f"capped/part-{j//8192:03}"
        seq=[words[i] for i in chunk]
        meta,_,values=cpu.encode(root,stage,seq,check,cache,heads,pins)
        rows[j:j+len(chunk)]=values
        log.append(meta)
        lane.write(root/plan["block"]/"progress.json",dict(
            stage="capped history",completedStrings=j+len(chunk),needed=len(order),parts=len(log)))
    assert len(order)==len(set(order)) and np.isfinite(rows).all()
    lut=np.full(len(words),-1,int)
    lut[order]=np.arange(len(order))
    assert np.all(lut[chosen[:,3:8]]>=0)
    g=chosen[:,10]
    groups=sorted(set(g),key=lambda j:seed("TP285-ca:"+str(j)))
    folds={c:i%5 for i,c in enumerate(groups)}
    f=np.array([folds[t] for t in g])
    assert np.allclose([weights[g==j].sum() for j in groups],1/len(groups))
    p=rows[lut[chosen[:,3]]]
    alternatives=rows[lut[chosen[:,4:8]]]
    reaction=rows[lut[chosen[:,9]]]-rows[lut[prev[:,3]]]
    lengths=np.array([len(words[i].split()) for i in chosen[:,9]])
    ids=exact(lengths,g,f,"community")
    valid=ids>=0
    option=alternatives-alternatives.mean(1,keepdims=True)
    y=chosen[:,8]
    assert min(y)>=0 and max(y)<4
    truth=np.eye(4)[y]-.25
    scores=np.zeros((len(y),4,3))
    for k in range(5):
        train=valid&(f!=k)
        test=valid&(f==k)
        for arm,a in enumerate((np.zeros_like(p),reaction[ids.clip(0)],reaction)):
            check()
            x=np.concatenate([option,option*p[:,None,:],option*a[:,None,:]],axis=2)
            sd=x[train].reshape(-1,x.shape[-1]).std(0).clip(1e-6)
            v=(x/sd).reshape(len(y),4,-1)
            t=v[train].reshape(-1,x.shape[-1])
            counts=np.bincount(g[train])
            wt=np.repeat(1/counts[g[train]],4)
            wt*=len(wt)/wt.sum()
            b=np.linalg.solve((t.T*wt)@t+100*np.eye(t.shape[1]),(t.T*wt)@truth[train].ravel())
            scores[test,:,arm]=4*v[test]@b
    logits=scores[valid]
    losses=logsumexp(logits,axis=1)-logits[np.arange(len(logits)),y[valid]]
    path=dest/"forecast.npz"
    if not path.exists():
        features.batchwrite(path,fold=f,component=g,target=y,included=valid,donor=ids,length=lengths,
                            logits=logits,loss=losses,order=order)
    with np.load(path,allow_pickle=False) as z:
        assert np.array_equal(z["logits"],logits)
    return dict(parts=log,needed=len(order),inherited=len(cache),panel=report(losses,g[valid],"community"),
                excluded=int(sum(~valid)),pin=lane.pin(path),largest=float(1/len(np.unique(g[valid]))),
                turnCounts=np.bincount(chosen[valid,2]).tolist(),ng=ref["digest"])


def run(root,plan,unit,check):
    assert unit=="TP285-reactions"
    return component(root,plan,check)
