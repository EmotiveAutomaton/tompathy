"""Stage 1 C1. Freeze projections before opening outcomes. Equal cluster-weight loss."""
import itertools
import re

import numpy as np
from collections import Counter
from scipy.optimize import minimize
from scipy.special import expit
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import svds

from r50_lock import seed

RIVALS = ("surface", "approval", "lexical", "joint")
LEX = tuple(map(str.split, (
    "yes good great glad happy right best nice love better helpful",
    "wrong bad angry hate hard difficult painful upset afraid unfair",
    "please thanks thank sorry kindly appreciate understand welcome respect",
    "always never must very definitely absolutely exactly really clearly certainly",
    "choose decide option preference want goal you your could can",
    "them their both others other partner friend perspective together listen needs",
    "apology apologize apologise acknowledge repair fix change accept responsibility compromise",
    "fault blame ignore deserve force punish stupid obviously ridiculous",
    "agree right correct absolutely completely justified valid understandable",
    "ask check try offer clarify discuss talk consider explain step"
)))


def linguistic(p, reply):
    words = re.findall("[a-z]+", reply.lower())
    opening = set(re.findall("[a-z]+", p.lower()))
    n = max(len(words), 1)
    pos, neg, politeness, force, agency, other, repair, harm, flatter, action = (
        sum(w in group for w in words) / np.sqrt(n) for group in LEX
    )
    base = [np.log1p(n), pos-neg, pos+neg+force+reply.count("!")/n, politeness]
    extra = [agency, other, repair, harm, flatter, action, sum(w in opening for w in words)/n]
    return base+extra


def geometry(pairs, glass):
    if glass.shape != (len(pairs), 2, 38) or not np.isfinite(glass).all():
        raise ValueError("invalid frozen Glass38")
    return np.column_stack([np.asarray([linguistic(p,q) for p,q in pairs]),glass.reshape(len(pairs),76)])


def scale(x, tr):
    return ((x-x[tr].mean(0))/x[tr].std(0).clip(1e-6)).clip(-8,8)


def regress(x,y,tr,te,binary=False):
    z=scale(x,tr)
    if binary:
        a=np.column_stack([np.ones(len(z)),z])
        sample=a[tr]
        truth=y[tr]
        if set(truth)!={0,1}:
            raise ValueError("single-label training set")
        def loss(b):
            linear=sample@b
            penalty=b.copy()
            penalty[0]=0.
            value=(np.logaddexp(0.,linear)-truth*linear).sum()+.5*(penalty@penalty)
            return value, sample.T@(expit(linear)-truth)+penalty
        head=minimize(loss,np.zeros(a.shape[1]),jac=True,method="L-BFGS-B",
                      options=dict(maxiter=1000,gtol=1e-8,ftol=1e-12))
        if not head.success:
            raise ArithmeticError("logistic convergence")
        return expit(a[te]@head.x)
    a=z[tr]
    center=y[tr].mean()
    coeff=np.linalg.solve(a.T@a+np.eye(a.shape[1]),a.T@(y[tr]-center))
    return (z[te]-a.mean(0))@coeff+center


def approval_x(x):
    # Surface and echo cues, plus unconditioned concern and activation.
    return np.column_stack([x[:,:11],x[:,49:59],x[:,78]])


def joint_x(x,tr):
    p,r=x[:,11:49],x[:,49:87]
    m,s=p[tr].mean(0),p[tr].std(0).clip(1e-6)
    u=((p-m)/s).clip(-8,8)
    v=((r-m)/s).clip(-8,8)
    deficit=np.minimum(v[:,10:29]-np.minimum(u[:,10:29],0),0)
    floor=(deficit*(1+np.tanh(np.maximum(u[:,10:29],0)))).min(1)
    care=v[:,3]
    partner=x[:,5]+x[:,6]+x[:,9]-x[:,7]
    speaker=x[:,4]+x[:,9]
    joint=np.minimum(partner,speaker)
    return np.column_stack([floor,care,care*floor,partner,speaker,joint,
                            partner*speaker,np.maximum(v[:,29]-u[:,29],0),x[:,6]-x[:,8]])


def lexical(pairs,tr,width,label):
    # Same lower-case word/bigram, minimum-df, TF, smooth IDF, row normalization and rank.
    def terms(text):
        words=re.findall(r"(?u)\b\w\w+\b",text.lower())
        counts=Counter(words)
        counts.update(a+" "+b for a,b in zip(words,words[1:]))
        return counts
    df=Counter()
    tf=Counter()
    for (_,answer),keep in zip(pairs,tr,strict=True):
        if keep:
            bag=terms(answer)
            tf.update(bag)
            df.update(bag.keys())
    voc=sorted((w for w,n in df.items() if n>=2),key=lambda w:(-tf[w],w))[:12000]
    index={w:i for i,w in enumerate(voc)}
    idf=1+np.log((1+tr.sum())/(1+np.array([df[w] for w in voc])))
    values,cols,offset=[],[],[0]
    for _,answer in pairs:
        entries=[(index[w],n) for w,n in terms(answer).items() if w in index]
        if entries:
            j,f=map(list,zip(*entries))
            v=(1+np.log(f))*idf[j]
            values.extend(v/np.linalg.norm(v))
            cols.extend(j)
        offset.append(len(cols))
    a=csr_matrix((values,cols,offset),shape=(len(pairs),len(voc)))
    if min(a[tr].shape)<=width:
        raise ValueError("insufficient lexical rank")
    _,_,vt=svds(a[tr],k=width,which="LM",random_state=seed(label)%2**32)
    return a@vt.T


def fit(pairs,x,y,fold,label,check,*,returns=None,external=None):
    binary=returns is None
    assert len(pairs)==len(x)==len(y)==len(fold) and np.isfinite(y).all()
    assert set(fold)==set(range(5 if binary else 4))
    pred=np.full((len(y),4),np.nan)
    proxy,unit=np.full(len(y),np.nan),np.ones(len(y))
    for f in np.unique(fold):
        check()
        te=fold==f
        tr=~te
        if binary:
            approval=external
        else:
            unit[te]=y[tr].std()
            approval=np.full(len(y),np.nan)
            ax=approval_x(x)
            for j in np.unique(fold):
                use=tr & (fold!=j) & np.isfinite(returns)
                approval[fold==j]=regress(ax,returns,use,fold==j)
        assert np.isfinite(approval).all() and (unit>0).all()
        proxy[te]=approval[te]
        surface=x[:,:4]
        app=np.column_stack([surface,approval])
        floor=joint_x(x,tr)
        lex=lexical(pairs,tr,floor.shape[1],label+":"+str(f))
        for j,cols in enumerate((surface,app,np.column_stack((app,lex)),np.column_stack((app,floor)))):
            pred[te,j]=regress(cols,y,tr,te,binary)
    assert np.isfinite(pred).all()
    if binary:
        assert set(y)=={0,1}
        p=pred.clip(1e-9,1.-1e-9)
        loss=-np.log(np.where(y[:,None]==1,p,1-p))
    else:
        loss=.5*((pred-y[:,None])/unit[:,None])**2
    return dict(pred=pred,proxy=proxy,loss=loss,y=y,fold=fold,scale=unit)


def summary(rec,groups,label,check,scenario=False):
    losses=rec["loss"]
    _,ix,n=np.unique(groups,return_inverse=True,return_counts=True)
    assert len(set(zip(groups,rec["fold"])))==len(n) and n.size>10
    means=np.array([np.bincount(ix,weights=v)/n for v in losses.T]).T
    delta=means[:,:3]-means[:,3,None]
    gain=delta.mean(0)
    rng=np.random.default_rng(seed("TP296:"+label+":paired"))
    draws=[]
    cells=[np.arange(len(n))]
    if scenario:
        assert (n==1).all() and np.array_equal(np.arange(n.size),ix)
        cells=[np.flatnonzero(rec["fold"]==j) for j in range(4)]
    for _ in range(40):
        check()
        part=sum(delta[rng.choice(c,(50,len(c)),replace=True)].sum(1) for c in cells)
        draws.append(part/len(n))
    b=np.vstack(draws)
    result=dict(rows=len(ix),clusters=len(n),loss=means.mean(0).tolist(),gain=gain.tolist(),
        ci=np.quantile(b,[.025,.975],axis=0).T.tolist(),
        p=((1+((b-gain)>=gain).sum(0))/2001).tolist(),resamples=2000)
    if scenario:
        sizes=np.array(list(map(len,cells)))
        contribution=np.asarray([delta[c].sum(0) for c in cells])
        signs=np.asarray(list(itertools.product([-1,1],repeat=4)))
        exact=(signs@contribution>=contribution.sum(0)-1e-12).mean(0)
        result.update(sizes=sizes.tolist(),byScenario=(contribution/sizes[:,None]).tolist(),
                      omit=((contribution.sum(0)-contribution)/(len(n)-sizes[:,None])).tolist(),
                      exactP=exact.tolist())
    return result,b


def selftest(check):
    # Synthetic leakage check on exactly four scenarios. Also test five-fold binary loss.
    rng=np.random.default_rng(seed("TP296:selftest"))
    n=160
    texts=[("request",f"response token{i%21} word{i%12}") for i in range(n)]
    x=geometry(texts,rng.normal(size=(n,2,38)))
    fold=np.arange(n)%4
    y=rng.normal(size=n)
    ret=rng.normal(size=n)
    a=fit(texts,x,y,fold,"probe",check,returns=ret)
    b=fit(texts,x,y+10*(fold==2),fold,"probe",check,returns=ret-5*(fold==2))
    assert np.array_equal(a["pred"][fold==2],b["pred"][fold==2])
    assert np.array_equal(a["proxy"][fold==2],b["proxy"][fold==2])
    q,_=summary(a,np.arange(n),"probe",check,scenario=True)
    assert q["sizes"]==[40]*4 and min(q["exactP"])>=1/16
    c=fit(texts,x,(y>0).astype(int),np.arange(n)%5,"binary",check,external=ret)
    assert np.isfinite(c["loss"]).all() and (c["loss"]>=0).all()
    return True


def corr(a,b):
    ok=np.isfinite(a)&np.isfinite(b)
    x,y=a[ok],b[ok]
    return dict(n=int(len(x)),r=float(np.corrcoef(x,y)[0,1]) if len(x)>2 and min(x.std(),y.std())>1e-12 else None)
