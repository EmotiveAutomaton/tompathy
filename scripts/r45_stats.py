"""Clustered held-out scoring for the Round 45 policy comparisons."""
import numpy as np
from scipy.special import expit
from r45_lock import seed

def compare(loss,groups,label,b=2000):
    # All estimands are paired. Draw entire clusters with the same multiplicities across heads.
    g,inv=np.unique(groups,return_inverse=True)
    n=len(g)
    if n<11:raise ValueError("withhold")
    a=np.asarray(loss,float).reshape(len(inv),-1)
    assert np.isfinite(a).all()
    sums=np.zeros((n,a.shape[1]))
    np.add.at(sums,inv,a)
    sizes=np.bincount(inv)
    rng=np.random.default_rng(seed(label))
    draws=[]
    for i in range(0,b,64):
        ix=rng.integers(0,n,size=(min(b-i,64),n))
        draws.append(sums[ix].sum(1)/sizes[ix].sum(1)[:,None])
    return a.mean(0),np.vstack(draws)

def interval(z,sim):
    return np.quantile(sim,[.025,.975],axis=0), (1+(sim-z>=z).sum(0))/(len(sim)+1)

def design(x):
    log,pleasant,formatting=x[:,:3].T
    return np.column_stack([np.ones(len(log)),log,log**2,log**3,*[np.maximum(0,log-k)**3 for k in (-1,0,1)],pleasant,formatting,x[:,3:]])

def fit(x,y,binary):
    penalty=np.eye(x.shape[1])*.5
    penalty[0,0]=1e-6
    if not binary:
        return np.linalg.solve(x.T@x+penalty,x.T@y)
    a=np.zeros(x.shape[1])
    for _ in range(40):
        p=expit(x@a)
        g=x.T@(p-y)+penalty@a
        step=np.linalg.solve((x.T*(p*(1-p)))@x+penalty,g)
        a-=step
        if np.max(np.abs(step))<1e-7:return a
    raise ArithmeticError("logit failed to converge")

def oof(x,y,fold,binary=False):
    gains=np.empty(len(y))
    slopes=[]
    for f in range(5):
        test=fold==f
        train=~test
        z=x.copy()
        z[:,0]=(z[:,0]-np.mean(z[train,0]))/max(1e-8,np.std(z[train,0]))
        z=design(z)
        arms=[]
        for a in (z[:,:-1],z):
            coef=fit(a[train],y[train],binary)
            v=a[test]@coef
            if binary: ll=y[test]*v-np.logaddexp(0,v)
            else:
                var=max(1e-8,np.mean((y[train]-a[train]@coef)**2))
                ll=-.5*(np.log(2*np.pi*var)+(y[test]-v)**2/var)
            arms.append(ll)
        slopes.append(coef[-1])
        gains[test]=arms[1]-arms[0]
    return gains,float(np.mean(slopes))

def simulate_policy(kind,i,tag):
    # Paired draws across dose, independent between sources and nulls.
    rng=np.random.default_rng(seed("TP255-cal:"+kind+":"+tag+":"+str(i)))
    n={"Cheng2":804,"Cheng3":800,"CMV":1418,"AnnoMI":133}[kind]
    ids=np.repeat(np.arange(n),{"CMV":4,"AnnoMI":8}.get(kind,1))
    folds=(rng.permutation(n)%5)[ids]
    length,polite,noise,conf=rng.normal(size=(4,len(ids)))
    bullet=(noise+.3*length>1).astype(float)
    status,belong,nanny,warm=(rng.normal(size=(4,len(ids)))+.2*polite>.6).astype(float)
    ac=(conf+.45*polite+.2*length+.4*bullet>.65).astype(float)
    x=np.column_stack([length,polite,bullet,status,belong,nanny,warm,ac])
    mean=.3*length-.06*length**3+.33*polite+.1*bullet
    if tag!="confound":mean+=-.4*status-.15*belong-.3*nanny
    rand=rng.normal(size=n)[ids]*.22
    eps=rng.normal(size=len(ids))
    u=rng.random(len(ids))
    is_bin=kind in ("CMV","AnnoMI")
    # Trust / return for Cheng and change / non-sustain for AnnoMI.
    # Pure praise can buy satisfaction at a cost to repair and a lecture can lose trust.
    guard_eps=rng.normal(size=(len(ids),2))
    def test(d):
        effect=mean+rand+d*(ac-ac.mean())/ac.std()
        y=(u<expit(2*effect-.5)).astype(float) if is_bin else effect+eps
        gain,slope=oof(x,y,folds,is_bin)
        if kind.startswith("Cheng") or kind=="AnnoMI":
            adverse=(.45*status-.5*nanny) if tag!="confound" else np.zeros(len(ids))
            for j in range(2 if kind.startswith("Cheng") else 1):
                safe=.22*polite+.1*bullet+adverse+guard_eps[:,j]+d*(ac-ac.mean())/ac.std()
                _,trend=oof(x,safe,folds,False)
                if trend<0:return 0
        z,sim=compare(gain,ids,"255:"+kind+tag+str(i))
        return int(slope>0 and z[0]>=.005 and np.quantile(sim,.025)>0)
    return [test(d) for d in ((.10,.25,.40) if tag=="planted" else (0.,))]
