"""Exact word-count stranger controls. Fold and group both matter."""
from collections import defaultdict

import numpy as np
import word_table_lane as lane
from r46_features import batchwrite
from r48_lock import seed
from scipy.special import expit


def exact(length,group,fold,label):
    """Derange by component within fold, without outcome access."""
    rng=np.random.default_rng(seed("TP285-donor:"+label))
    pools=defaultdict(list)
    for i in rng.permutation(len(length)):
        pools[fold[i],length[i]].append(int(i))
    donor=np.full(len(group),-1,int)
    for pool in pools.values():
        groups=defaultdict(list)
        for i in pool:
            groups[group[i]].append(i)
        if len(groups)<2:continue
        for k,rows in groups.items():
            other=[j for g in groups if g!=k for j in groups[g]]
            donor[rows]=rng.choice(other,len(rows),replace=len(other)<len(rows))
    ok=donor>=0
    assert np.all(group[ok]!=group[donor[ok]]) and np.all(fold[ok]==fold[donor[ok]])
    assert np.array_equal(length[ok],length[donor[ok]])
    return donor


def score(y,g,f,arms,check):
    from sklearn.linear_model import LogisticRegression
    assert len(set(zip(g,f)))==len(set(g))
    assert set(np.unique(f))==set(range(5))
    logits=np.full((len(y),3),np.nan)
    for j in range(5):
        tr=f!=j
        for k,x in enumerate(arms):
            check()
            z=(x-x[tr].mean(0))/x[tr].std(0).clip(1e-6)
            model=LogisticRegression(C=.01,max_iter=500,tol=1e-7)
            model.fit(z[tr],y[tr].astype(int))
            assert model.n_iter_[0]<500
            logits[~tr,k]=model.decision_function(z[~tr])
    assert np.isfinite(logits).all()
    return logits


def report(losses,groups,key):
    uniq, ix=np.unique(groups,return_inverse=True)
    assert len(uniq)>=11
    delta=losses[:,:2]-losses[:,[2]]
    agg=np.zeros((len(uniq),2))
    np.add.at(agg,ix,delta)
    agg/=np.bincount(ix)[:,None]
    rng=np.random.default_rng(seed("TP285-cluster:"+key))
    samples=np.vstack([agg[rng.integers(0,len(agg),(50,len(agg)))].mean(1) for _ in range(40)])
    lo,hi=np.quantile(samples,[.025,.975],axis=0)
    return dict(n=len(groups),clusters=len(uniq),gain=agg.mean(0).tolist(),
                lower=lo.tolist(),upper=hi.tolist(),loss=losses.mean(0).tolist())


def evaluate(root,key,rows,h,y,g,f,check,wiki=False):
    length=np.array([len(t[1].split()) for t in rows])
    repeated=2 if wiki else 1
    ids=exact(length,np.repeat(g,repeated),np.repeat(f,repeated),key)
    keep=(ids.reshape(-1,repeated)>=0).all(axis=1)
    origin=h[:,0]
    def couple(second):
        diff=second-origin
        return np.column_stack([origin,diff,origin*diff])
    def arm(z):
        return z[::2]-z[1::2] if wiki else z
    arms=[arm(v)[keep] for v in (origin,couple(h[ids.clip(0),1]),couple(h[:,1]))]
    logits=score(y[keep],g[keep],f[keep],arms,check)
    loss=np.logaddexp(0,logits)-y[keep,None]*logits
    result=report(loss,g[keep],key)
    p=root/"reactions"/(key+".npz")
    if not p.exists():
        batchwrite(p,groups=g,fold=f,truth=y,length=length,donor=ids,
                   included=keep,logits=logits,loss=loss)
    with np.load(p,allow_pickle=False) as z:
        assert np.array_equal(z["logits"],logits) and np.array_equal(z["donor"],ids)
    return dict(result,eligible=len(g),excluded=int((~keep).sum()),forecast=lane.pin(p))


def workstation(root,check):
    from r47_games import panels
    from r47_rooms import cache
    from r46_text import wiki
    old=root.parents[1]/"r46/dec26a"
    last=root.parents[1]/"r47/dec28a"
    bound=lane.read(last/"results/TP276-bind.json")["result"]["panels"]
    folder=root/"reactions"
    folder.mkdir(exist_ok=True)
    result={}
    for key in ("wiki","C4","B5"):
        check()
        if key=="wiki":
            rows,labels,g,(f,_)=wiki(old,check)
            h,_,_=cache(old,"wiki",rows)
            y=labels["attack"]
        else:
            rows,h,_,y,g,f=panels(old,key,check,bound)
            # TP285 requires a new five-fold split of intact games.
            order=sorted(set(g),key=lambda j:seed(f"TP285-game:{key}:{j}"))
            idx={k:i%5 for i,k in enumerate(order)}
            f=np.array([idx[j] for j in g])
        result[key]=evaluate(root,key,rows,h,y,g,f,check,wiki=key=="wiki")
    return dict(component="W",panels=result,arms=["solo","yoked","reaction"],d4=False)
