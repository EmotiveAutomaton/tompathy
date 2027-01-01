"""TP293. Synthetic voice swaps and non-recording ASGI timing."""
import hashlib
from pathlib import Path
import numpy as np
from scipy.special import expit
import word_table_lane as lane
from r49_partner import strangers
from r50_lock import seed


def layout(root):
    from r50_speech import receipt
    old=root.parents[1]/"r49/dec30a"
    rec=receipt(old,"TP287-infoloss-audit")
    table=old/"scrub"/rec["binding"]/"seamless.npz"
    link=old/"strangers/matched.npz"
    assert lane.pin(table)==rec["partner"]["summary"]
    assert lane.pin(link)==lane.read(root/"results/TP293-bind.json")["result"]["matched"]
    with np.load(table,allow_pickle=False) as data, np.load(link,allow_pickle=False) as matched:
        idx=data["index"]
        assert len(np.unique(idx))==len(idx)==4982 and idx.min()>=0 and idx.max()<12444
        groups,fold=matched["groups"][idx],matched["folds"][idx]
    assert len(set(zip(groups,fold)))==len(np.unique(groups))==26
    return groups,fold,lane.pin(table)


def predict(x,y,fit):
    a=x[fit]
    return x@np.linalg.solve(a.T@a+10*np.eye(a.shape[1]),a.T@y[fit])


def world(i,groups,fold,prior=None):
    rng=np.random.default_rng(seed(f"dual-{i}"))
    n=len(groups)
    words=rng.normal(size=(n,4))
    latent=rng.normal(size=n)
    upper=words[:,0]+rng.normal(size=n)*.1
    low=.68*upper+latent+rng.normal(size=n)*.5
    delta=latent+rng.normal(size=n)*.8
    x=np.column_stack((np.ones(n),words))
    time=rng.lognormal(size=n)
    donor=strangers(groups,fold,time,rng)
    # A disjoint out-of-component yoke breaks the voice link in the null.
    yoked=strangers(groups,fold,time,rng)
    u=rng.uniform(size=n)
    common=x@np.array([0.,.36,.22,-.25,.24])
    y=np.column_stack([u<expit(common+.79*v) for v in (latent[yoked],latent)]).astype(float)
    diff=np.zeros((n,2,2))
    selected=[]
    leaks=[]
    for j in range(5):
        test=fold==j
        tune=fold==(j+1)%5
        fit=~(tune|test)
        s2=low-predict(np.column_stack((np.ones(n),upper)),low,fit)
        arms=[s2,delta]
        # Leakage is squared correlation on the inner fold. Select by preservation
        # of an independently known synthetic source, without any outcome access.
        def r2(a,b):
            return float(np.corrcoef(a[tune],b[tune])[0,1]**2)
        eligible=[(r2(a,latent),k,r2(a,words[:,0])) for k,a in enumerate(arms) if r2(a,words[:,0])<.15]
        if not eligible:
            raise ValueError("No eligible map")
        _,k,leak=max(eligible)
        selected.append(k+2)
        leaks.append(leak)
        def loss(features):
            logits=4*(predict(features,y-.5,fit)[test])
            return np.logaddexp(0,logits)-y[test]*logits
        dual=loss(np.column_stack((x,arms[k])))
        diff[test,:,0]=loss(x)-dual
        diff[test,:,1]=loss(np.column_stack((x,arms[k][donor])))-dual
    byspeaker=np.array([diff[groups==g].mean(0) for g in np.unique(groups)])
    draws=rng.integers(len(byspeaker),size=(2000,len(byspeaker)))
    ci=np.quantile(byspeaker[draws].mean(1),.025,axis=0)
    original=dict(call=(ci>0).all(1).tolist(),selected=selected,leak=max(leaks),lower=ci.tolist())
    assert prior==original
    # Reuse identical predictions and identical speaker-component draws.
    weight=np.unique(groups,return_counts=True)[1][draws][:,:,None,None]
    turns=(weight*byspeaker[draws]).sum(1)/weight.sum(1)
    bound=np.quantile(turns,.025,axis=0)
    return dict(call=(bound>0).all(1).tolist(),selected=selected,leak=max(leaks),lower=bound.tolist())


def compute(root,name,check):
    if name=="TP293-cal-stream":
        from r50_clock import benchmark
        return benchmark(root,check)
    assert name=="TP293-cal"
    groups,fold,source=layout(root)
    previous=lane.read(root/"results"/(name+".json"))
    assert previous["block"]=="jan01a-w04"
    previous_chain=hashlib.sha256()
    folder=root/"per-turn"/name
    folder.mkdir(exist_ok=True,parents=True)
    rows=[]
    chain=hashlib.sha256()
    operator=lane.pin(Path(__file__))
    for i in range(200):
        check()
        p=folder/f"{i:03}.json"
        earlier=root/"controls"/name/p.name
        previous_chain.update(bytes.fromhex(lane.pin(earlier)))
        if not p.exists():
            value=world(i,groups,fold,lane.read(earlier)["world"])
            lane.write(p,dict(i=i,source=source,operator=operator,world=value))
        saved=lane.read(p)
        assert (saved["source"],saved["operator"],saved["i"])==(source,operator,i)
        rows.append(saved["world"])
        chain.update(bytes.fromhex(lane.pin(p)))
    a,b=np.sum([r["call"] for r in rows],axis=0).tolist()
    leak=max(r["leak"] for r in rows)
    assert previous_chain.hexdigest()==previous["result"]["chain"]
    return dict(original=previous["result"],priorPin=lane.pin(root/"results"/(name+".json")),
                source=source,folds=np.bincount(fold).tolist(),components=26,rows=len(fold),
                false=a,recovered=b,selected=np.bincount(np.ravel([r["selected"] for r in rows]))[2:].tolist(),
                leakage=leak,passed=a<=8 and b>=188 and leak<.15,panels=200,chain=chain.hexdigest())
