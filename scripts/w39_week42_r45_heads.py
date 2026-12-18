"""TP205. Use only training writers to choose a third, including its 20-rating corners."""
import hashlib
import time

import numpy as np
from scipy.special import expit
from scipy.optimize import minimize
from scipy.stats import rankdata
from w39_event import RATINGS
from w39_week42_r44_builds import corners

FEEL45 = ('anger','fear','sadness','disgust','shame')
PENALTY45 = 1.0  # Choose once on the all-events specification, before inspecting scores.


def split45(who):
    for keys in np.array_split(np.random.default_rng(0).permutation(np.unique(who)),5):
        yield np.isin(who,keys)


def design45(w,f,who,y):
    with np.load(w/'copies/events.npz',allow_pickle=False) as d:
        a=d['Y'].astype(float)
        assert np.array_equal(f,d['emotion']) and np.array_equal(who,d['writer'])
    ix=RATINGS.index('intensity')
    assert np.array_equal(a[:,ix],y) and a.shape==(6600,22) and np.isfinite(a).all()
    a=np.delete(a,[ix,RATINGS.index('goal_relevance')],axis=1)
    for i,test in enumerate([*split45(who),np.zeros(len(who),bool)]):
        train=~test
        far=-corners(a[train],f[train],who[train],0)[:,1]
        assert len(set(who[test])&set(who[train]))==0 and np.isfinite(far).all()
        yield i,test,far


def choose45(truth,rank,seed):
    pos=np.flatnonzero(truth)
    rng=np.random.default_rng(seed)
    assert np.isfinite(rank).all() and len(pos)>=3
    n=len(pos)//3
    tie=rng.permutation(pos)
    return tie[np.argsort(-rank[tie],kind='stable')[:n]]


def fit45(x,truth,selected):
    neg=np.flatnonzero(~truth)
    assert truth[selected].all() and len(set(selected))==len(selected)
    z=x[np.r_[selected,neg]]
    target=np.arange(len(z))<len(selected)
    def loss(b):
        u=z@b[:-1]+b[-1]
        err=expit(u)-target
        return ((np.logaddexp(0,u)-target*u).sum()+PENALTY45*(b[:-1]@b[:-1])/2,
                np.r_[z.T@err+PENALTY45*b[:-1],err.sum()])
    r=minimize(loss,np.zeros(x.shape[1]+1),method='L-BFGS-B',jac=True,
               options=dict(maxiter=500,ftol=1e-10,gtol=1e-6))
    if not r.success or not np.isfinite(r.x).all():raise ValueError('Corner logistic failed')
    return r.x


def fixture45():
    x=np.arange(-12,13,dtype=float)[:,None]
    truth=x[:,0]>0
    a=choose45(truth,x[:,0],0)
    assert set(a)==set(range(21,25)) and fit45(x,truth,a)[0]>0
    ids=np.arange(len(x))//2
    assert np.all(np.sum(list(split45(ids)),axis=0)==1)


def build45(w,f,who,y,check):
    start=time.monotonic()
    fixture45()
    rows=[];h=hashlib.sha256()
    for i,t,far in design45(w,f,who,y):
        check()
        h.update(np.asarray(far,dtype='<f8').tobytes())
        for k in FEEL45:
            m=f[~t]==k
            selected=choose45(m,far,[i,0])
            strong=choose45(m,y[~t],[i,1])
            rows.append([i,k,int(m.sum()),len(selected),len(np.intersect1d(selected,strong)),int(sum(t&(f==k)))])
    return dict(rows=rows,penalty=PENALTY45,ratings=20,fitFolds=5,seed=0,
                farPin=h.hexdigest(),seconds=time.monotonic()-start)
