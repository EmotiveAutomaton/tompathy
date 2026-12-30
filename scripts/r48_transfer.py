"""Two workstation domains for TP285, never exporting rows or matrices."""
import json
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r46_features import batchwrite
from r48_lock import seed


def load_pair(root, name, check):
    from r45_archive25 import CMV, projection
    from r45_tp258_ext_awry import convert
    from r46_text import wiki
    from r47_rooms import cache

    old=root.parents[1]/"r46/dec26a"
    if name=="wiki":
        rows,labels,groups,(fold,mask)=wiki(old,check)
        y=labels["attack"]
        held=fold==0
    else:
        src=projection(CMV,check)
        with (src/"opening_pairs.jsonl").open("rb") as stream:
            texts,_,y,split=convert(map(json.loads,stream),check)
        rows=list(zip(texts[::2],texts[1::2],strict=True))
        held=split=="test"
        assert len(y)==2568
    g,_,h=cache(old,name,rows)
    with np.load(old/"glass"/name/"inputs.npz",allow_pickle=False) as z:
        x=z["base"][z["indices"]].astype(float)
    def difference(v):
        d=v[:,1]-v[:,0]
        return d[::2]-d[1::2]
    assert len(g)==2*len(y)
    return difference(x),difference(g),y,held,h


def predict(source,target,name,check):
    x,g,y,held,_=source
    a,b,c,test,_=target
    source_train=~held
    src=x[source_train]
    t=g[source_train]
    assert len(src)>384
    # No target-test inputs enter the representation or scale estimates.
    u=np.linalg.eigh(src.T@src)[1][:,-38:]
    rng=np.random.default_rng(seed("TP285-adapt:"+name))
    perm=rng.permutation(np.flatnonzero(~test))
    assert len(perm)>=128
    logits=[]
    for k in (0,32,64,128):
        pick=perm[:k]
        assert not np.any(test[pick])
        X=np.vstack((src,a[pick]))
        Z=np.vstack((t,b[pick]))
        Y=np.concatenate([y[source_train],c[pick]])
        C=X.T@Z/len(Z)
        basis=np.linalg.qr(C,mode="complete")[0][:,38:]
        assert abs(basis.T@C).max()<1e-10
        preds=[]
        for train,evaluation in [
            (Z,b[test]), (X@u,a[test]@u), (X,a[test]),
            (np.column_stack((Z,X@basis)),np.column_stack((b[test],a[test]@basis)))]:
            check()
            sd=train.std(0).clip(1e-6)
            z=train/sd
            coef=np.linalg.solve(z.T@z+100*np.eye(z.shape[1]),z.T@(2*Y-1))
            preds.append(2*(evaluation/sd)@coef)
        logits.append(np.column_stack(preds))
    return np.stack(logits),c[test],perm[:128]


def run(root,check):
    panels={k:load_pair(root,k,check) for k in ("wiki","private-forum")}
    out={}
    for src,dst in [("wiki","private-forum"),("private-forum","wiki")]:
        check()
        name=src+"-to-"+dst
        logits,y,adapt=predict(panels[src],panels[dst],name,check)
        assert np.isfinite(logits).all()
        loss=np.logaddexp(0,logits)-y[None,:,None]*logits
        rng=np.random.default_rng(seed("TP285-W:"+name))
        gains=loss[:,:,1:3]-loss[:,:,0:1]
        tab=[]
        for _ in range(20):
            check()
            idx=rng.integers(0,len(y),(100,len(y)))
            tab.append(gains[:,idx].mean(2))
        intervals=np.quantile(np.concatenate(tab,axis=1),[.025,.975],axis=1)
        f=root/(name+".npz")
        assert not f.exists()
        batchwrite(f,logits=logits,target=y,adapt=adapt,intervals=intervals)
        out[name]=dict(n=len(y),means=loss.mean(1).tolist(),gain=gains.mean(1).tolist(),
                       intervals=intervals.tolist(),forecast=lane.pin(f))
    return dict(arms=["Glass38","rank38","full384","twoLayer"],shots=[0,32,64,128],
                panels=out,source={k:v[4] for k,v in panels.items()},private=True)
