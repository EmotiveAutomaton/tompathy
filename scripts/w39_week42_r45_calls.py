"""Frozen equivalents of the TP202 workstation calls for the separate Spark namespace."""
import numpy as np
from scipy.stats import rankdata

STEPS=[('contrast',[],['contrast']),('own',[],['own']),('rest_after_own',['own'],['rest'])]


def standard(a,axis=0):
    sd=a.std(axis,keepdims=True)
    if np.any(sd<=0):
        raise ValueError("Constant score")
    return (a-a.mean(axis,keepdims=True))/sd


def call(op,y,l,who,own,rest,rot):
    blocks={k:z[:,None] for k,z in [('plain',l),('contrast',own+rest),('own',own),('rest',rest)]}
    r=op.run(y,blocks,who,['plain'],STEPS,rot={'contrast':(rot+rest)[:,:,None]},n_folds=5,B=2000,n_shuffle=200,seed=0)
    if r['void']:raise ValueError(r['reason'])
    return r


def partial(y,l,values,who,check):
    keys,ix=np.unique(who,return_inverse=True)
    data=np.column_stack([y,l,*values])
    def links(m):
        a=rankdata(m,axis=0)
        a-=a.mean(axis=0)
        a-=a[:,[1]]@(a[:,[1]].T@a)/(a[:,1]@a[:,1])
        return np.corrcoef(a[:,[0,2,3,4]].T)[0,1:]
    order=np.argsort(ix);parts=np.split(order,np.cumsum(np.bincount(ix))[:-1])
    rng=np.random.default_rng(0);draws=[]
    for i in range(2000):
        if i%100==0:check()
        sample=rng.integers(len(keys),size=len(keys))
        use=order[sample] if len(keys)==len(ix) else np.concatenate([parts[j] for j in sample])
        draws.append(links(data[use]))
    return np.column_stack([links(data),np.quantile(draws,[.025,.975],axis=0).T]).tolist()
