"""Predeclared held-speaker carrier checks on W. All arrays stay local."""
import csv
import hashlib
import os
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.covariance import LedoitWolf
from sklearn.utils.extmath import randomized_svd
import r47_cone as cone
import word_table_lane as lane
from r46_features import batchwrite
from r46_vocal import manifest
from r47_voice import parent
from r48_lock import seed


def sentence(old, base, tag):
    if tag=="crema":
        _,slug,name=cone.ARCHIVES[0]
        with zipfile.ZipFile(base/"open"/slug/"raw"/name) as z:
            items=sorted(f for f in z.namelist() if f.lower().endswith(".wav")
                         and not Path(f).name.startswith("."))
        return [Path(s).stem.split("_")[1] for s in items]
    p=lane.read(old/"tp273-plan.json")["inputs"]["C3b"]["proof"]
    path=manifest(base,p)("wav_manifest.csv")
    keys=[v[1] for v in lane.read(old/"tp273-wave13/C3b.json")]
    counts=Counter(keys)
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows=csv.reader(f)
        j=next(rows).index("sentence_code")
        return [row[j] for k,row in zip(keys,rows,strict=True) if counts[k]==1]


def inputs(root, tag, check):
    old, ext=parent(root)
    base=Path(os.environ["SOUNDING_LINE_DATA_ROOT"])
    folder=root/"carrier"
    folder.mkdir(exist_ok=True)
    dst=folder/(tag+".npz")
    if not dst.exists():
        keys=sentence(old,base,tag)
        n=len(keys)
        assert n=={"crema":7404,"C3b":6996}[tag]
        lo=np.empty((n,6144),np.float32)
        hi=np.empty_like(lo)
        form=np.zeros((n,4))
        actors=[]
        counts=[]
        bank=hashlib.sha256()
        for i,(f,person,sig,pin) in enumerate(cone.inventory(old,ext,base,tag)):
            if i%64==0:check()
            assert not pin or lane.pin(f)==pin
            bank.update(lane.pin(f).encode())
            with np.load(f,allow_pickle=False) as z:
                assert z["signature"].item()==sig
                s=z["signal"]
                assert s.shape==(13,3,768)
                assert ("acoustic" in z)==(tag=="crema")
                lo[i]=s[2:6,:2,:].reshape(-1)
                hi[i]=s[8:12][:,[0,2],:].reshape(-1)
                if tag=="crema":
                    a=z["acoustic"]
                    assert a.shape[1]==26
                    valid=(a[:,3]>=.5)&(a[:,20]<.5)
                    counts.append(int(valid.sum()))
                    if valid.any(): form[i]=np.median(a[valid,4:8],0)
                actors.append(person)
        assert len(actors)==len(keys) and all(keys)
        people=sorted(set(actors),key=lambda k:seed("TP283-speaker:"+tag+str(k)))
        a=np.array([people.index(p) for p in actors])
        c=np.unique(keys,return_inverse=True)[1]
        assert len(people)=={"crema":91,"C3b":20}[tag] and len(np.unique(c))>=8
        batchwrite(dst,lo=lo,hi=hi,form=form,actors=a,sentence=c,voiced=np.array(counts),
                   source=bank.hexdigest())
    with np.load(dst,allow_pickle=False) as z:
        return {k:z[k] for k in z.files}


def reduce(a, tr, rank, salt):
    x=a-a[tr].mean(0)
    _,_,vt=randomized_svd(x[tr],rank,n_iter=3,random_state=salt%2**32)
    return (x@vt.T).astype(float)


def erase(x, z, tr):
    """Oblique residualizer. The output axes retain their native variances."""
    x=x-x[tr].mean(0)
    z=z-z[tr].mean(0)
    z=z/z[tr].std(0).clip(1e-8)
    cross=x[tr].T@z[tr]/tr.sum()
    cov=LedoitWolf(assume_centered=True).fit(x[tr]).covariance_
    dual=np.linalg.solve(cov,cross)
    y=x-x@dual@np.linalg.pinv(cross.T@dual,rcond=1e-11)@cross.T
    err=abs(y[tr].T@z[tr]/tr.sum()).max()
    assert err<1e-6 and np.isfinite(y).all()
    return y,float(err)


def compare(y, a, c, fold, tag, check, omit=-1):
    side=(a%5==fold)&(a!=omit)
    other=(a%5==(fold+1)%5)&(a!=omit)
    values=[]
    for i in range(10):
        check()
        rng=np.random.default_rng(seed(f"TP283-carrier:{tag}:{fold}:{i}"))
        codes=rng.permutation(np.unique(c))
        left=np.isin(c,codes[:len(codes)//2])
        groups=[np.flatnonzero(mask) for mask in (side&left,other&left,other&~left)]
        n=min(map(len,groups))
        assert n>=30
        models=[cone.fit(y[rng.choice(g,n,replace=False)],12,
                         seed(f"TP283-cones:{tag}:{fold}:{i}:{min(j,1)}"))[0]
                for j,g in enumerate(groups)]
        values.append([float(cone.stability(models[0],t)) for t in models[1:]])
    return np.mean(values,axis=0)


def run(root,check,extension=False):
    assert lane.read(root/"results/TP283-cal.json")["result"]["passed"]
    results={}
    for tag in ("crema","C3b"):
        x=inputs(root,tag,check)
        a,c=x["actors"],x["sentence"]
        out=root/"carrier"
        estimates, errors, drops=[],[],[]
        if extension:
            assert (root/"results/TP283-carrier-killcheck.json").is_file()
        for j in range(5):
            check()
            lane.write(Path(__file__).parent.parent/"progress.json",dict(corpus=tag,fold=j))
            f=out/f"{tag}-{j}.npz"
            if not f.exists():
                assert not extension
                train=(a%5!=j)&(a%5!=(j+1)%5)
                low=reduce(x["lo"],train,128,seed(f"low:{tag}:{j}"))
                check()
                upper=reduce(x["hi"],train,32,seed(f"upper:{tag}:{j}"))
                if tag=="crema":
                    f0=x["form"].copy()
                    valid=x["voiced"]>0
                    f0[~valid]=np.median(f0[valid&train],axis=0)
                    upper=np.column_stack([upper,f0])
                y,error=erase(low,upper,train)
                # Demeaning never pools actors. Evaluation actors do not inform the fit.
                y=cone.center(y,a)
                projected=reduce(y,train,32,seed(f"cone:{tag}:{j}"))
                match=compare(projected,a,c,j,tag,check)
                batchwrite(f,z=projected,residual=error,match=match)
            with np.load(f,allow_pickle=False) as z:
                estimates.append(z["match"])
                errors.append(float(z["residual"]))
                if extension:
                    y=z["z"]
                    for actor in np.unique(a[np.isin(a%5,[j,(j+1)%5])]):
                        drops.append((j,int(actor),compare(y,a,c,j,tag,check,int(actor))))
        match,apart=np.mean(estimates,axis=0)
        row=dict(n=len(a),speakers=len(np.unique(a)),carriers=len(np.unique(c)),
                 formants=tag=="crema", voicedFrames=int(x["voiced"].sum()) if tag=="crema" else None,
                 noVoice=int(sum(x["voiced"]==0)) if tag=="crema" else None,
                 matched=float(match),disjoint=float(apart),gap=float(match-apart),
                 cleared=tag=="crema" and bool(match-apart<.12 and apart>.35),leakage=max(errors),
                 inputs=lane.pin(out/(tag+".npz")),folds=[lane.pin(out/f"{tag}-{j}.npz") for j in range(5)])
        if extension:
            gaps=[]
            for actor in np.unique(a):
                score=np.array(estimates)
                for j,i,value in drops:
                    if i==actor:score[j]=value
                gaps.append(float(np.mean(score[:,0]-score[:,1])))
            row.update(low=min(gaps),high=max(gaps))
        results[tag]=row
    return dict(results, passed=all(v["cleared"] for v in results.values()),
                temporalWavLM=False, rawDecodes=0)
