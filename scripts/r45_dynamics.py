"""Causal, unwhitened regime tournament. Matrix axes are panel, time, coordinate."""
import numpy as np
from scipy.linalg import eigh
from scipy.special import gammaln, softmax
from scipy.signal import lfilter
from r45_lock import seed

RANKS=(3,4,6,8,10,12,16)
FAMILIES=('hopfield','sticky','ged','polytope','hawkes','seqnmf')
HORIZONS=(1,3,6)

def made(kind,k,i,dose):
    r=np.random.default_rng(seed(f"TP261:{kind}:{k}:{i}"))
    n,t,d=40,64,6
    shape=(n,t,d)
    centres=r.normal(size=(max(k,1),d))
    centres-=centres.mean(axis=0)
    centres/=max(.1,centres.std())
    changes=r.random((n,t))<.11
    changes[:,0]=True
    idx=np.maximum.accumulate(np.arange(t)[None,:]*changes,axis=1)
    social=centres[r.integers(0,max(k,1),size=(n,t))[np.arange(n)[:,None],idx]]
    slope=np.cumsum(r.normal(0,.0018,shape),axis=1)
    trend=np.cumsum(slope+r.normal(0,.028,shape),axis=1)
    def innovations():
        # Common radial multiplier makes a multivariate t, not six independent univariates.
        shock=r.normal(size=shape)*np.sqrt(6/r.chisquare(6,(n,t,1)))
        bursts=r.normal(size=shape)*(r.random((n,t,1))<.08)
        return lfilter([1],[1,-.4],.40*shock+.28*bursts,axis=1)
    y=trend+innovations()
    u=trend*.3+innovations()
    if kind=='plant':
        y+=dose*social
        u+=dose*social
    if kind=='shot':
        direction=r.normal(size=(1,1,d))
        y+=lfilter([1],[1,-.89],r.exponential(size=(n,t,1))*(r.random((n,t,1))<.06),axis=1)*direction
    if kind=='echo':y[:,1:]+=.55*u[:,:-1]
    return y,u,social

def smooth(a,g):
    return lfilter([g],[1,g-1],a,axis=1)

def trend(x):
    # Local level, local slope and stationary AR(1) terms. Only filtered states.
    A=np.array([[1.,1,0],[0,1,0],[0,0,.55]])
    H=np.array([1.,0,1.])
    P=np.diag([1.,.003,.25])
    Q=np.diag([.008,.00002,.095])
    state=np.zeros((3,x.shape[0],x.shape[2]))
    out=[]
    for v in x.transpose(1,0,2):
        state=np.einsum('ij,jnd->ind',A,state)
        P=A@P@A.T+Q
        gain=P@H/(H@P@H+.2)
        state+=gain[:,None,None]*(v-state[0]-state[2])
        P-=np.outer(gain,H@P)
        out.append(np.concatenate(state,axis=1))
    return np.stack(out,axis=1)

def emission(res,df):
    # Same robust scatter fit for every arm. No test data in scatter or tail estimation.
    d=res.shape[1]
    jitter=1e-5*np.eye(d)
    shape=res.T@res/len(res)+jitter
    for _ in range(4):
        inv=np.linalg.inv(shape)
        weight=(df+d)/(df+np.sum((res@inv)*res,axis=1))
        shape=(res.T*weight)@res/len(res)+jitter
    const=gammaln((df+d)/2)-gammaln(df/2)-.5*(d*np.log(df*np.pi)+np.linalg.slogdet(shape)[1])
    inv=np.linalg.inv(shape)
    def score(v):
        return const-.5*(df+d)*np.log1p(np.maximum(0,np.sum((v@inv)*v,axis=1))/df)
    return score

def solve(x,y,n,lam=2):
    mu=x[:n].mean(0)
    x=(x-mu)/np.maximum(.01,x[:n].std(0))
    target=y[:n].mean(0)
    a=x[:n]
    coef=np.linalg.solve(a.T@a+lam*np.eye(x.shape[1]),a.T@(y[:n]-target))
    return y-target-x@coef

def distances(x,c):
    return np.maximum(0,(x*x).sum(-1,keepdims=True)+(c*c).sum(1)-2*(x@c.T))

def prototype(a,k,archetypes=False):
    # Farthest-first, with training-only Lloyd updates or constrained simplex corners.
    c=[a[np.argmin(np.sum(a*a,axis=1))]]
    d=distances(a,np.asarray(c))[:,0]
    for _ in range(k-1):
        c.append(a[np.argmax(d)])
        d=np.minimum(d,distances(a,np.asarray(c[-1:]))[:,0])
    c=np.stack(c)
    for _ in range(6):
        mask=np.eye(k)[distances(a,c).argmin(1)]
        mean=(mask.T@a)/np.maximum(1,mask.sum(0)[:,None])
        if archetypes:
            # Each vertex stays on the convex hull of training observations.
            corner=a[(a@mean.T).argmax(0)]
            c=.4*corner+.6*mean
        else:c=mean
    return c

def motifs(x,k,n):
    signed=np.concatenate([np.maximum(x,0),np.maximum(-x,0)],axis=-1)
    lag=np.stack([np.roll(signed,j,axis=1) for j in range(5)],axis=2)
    for j in range(1,5):lag[:,:j,j]=0
    a=lag.reshape(-1,5*signed.shape[-1])
    train=a[:n*x.shape[1]]
    basis=train[np.linspace(0,len(train)-1,k,dtype=int)]+.01
    for _ in range(7):
        # Nonnegative coding of trailing convolutions, never a centered window.
        code=train@basis.T
        gram=basis@basis.T
        act=code/(gram.sum(0)+1e-6)
        for _ in range(4):act*=code/(act@gram+1e-6)
        basis*=(act.T@train)/(act.T@act@basis+1e-6)
        basis/=np.maximum(1e-6,np.linalg.norm(basis,axis=1,keepdims=True))
    cross=a@basis.T
    gram=basis@basis.T
    z=cross/(gram.sum(0)+1e-6)
    for _ in range(6):z*=cross/(z@gram+1e-6)
    return z.reshape(*x.shape[:2],k)

def heads(x,partner,k,n):
    # All centroids and eigenspaces use only training sessions.
    mem=smooth(x,.32)
    c=prototype(mem[:n].reshape(-1,mem.shape[-1]),k)
    d=distances(mem,c)
    temp=np.maximum(.02,np.median(d[:n],axis=(0,1))*.2)
    hot=softmax(-d/temp,axis=-1)
    wash=smooth(hot,.14)
    yield np.concatenate([hot,wash,wash@c],axis=-1)
    # Sticky recurrence and state-dependent linear slopes. Partner state tilts the logits.
    evidence=softmax(-distances(x,c)/temp,axis=-1)
    prob=np.ones((len(x),k))/k
    post=[]
    for s in range(x.shape[1]):
        prob=evidence[:,s]*(.90*prob+.10/k)
        prob=prob/(prob.sum(-1,keepdims=True)+1e-15)
        post.append(prob)
    z=np.stack(post,axis=1)
    yield np.concatenate([z,z@c,z*((x@c.T)/x.shape[-1])],axis=-1)
    # Ratio of plateau and burst covariance using positive trailing level filters.
    scale=np.concatenate([x,smooth(x,.5),smooth(x,.18),smooth(x,.055)],axis=-1)
    slow=smooth(scale,.12)
    quick=scale-slow
    def cov(t):
        t=t[:n].reshape(-1,t.shape[-1])
        return np.cov(t,rowvar=False)+1e-4*np.eye(t.shape[-1])
    _,vec=eigh(cov(slow),cov(quick))
    yield np.tanh(slow@vec[:,-k:])
    hull=prototype(mem[:n].reshape(-1,x.shape[-1]),k,True)
    weights=softmax(-distances(mem,hull)/2,axis=-1)
    step=1/(np.linalg.norm(hull,2)**2+1e-5)
    for _ in range(6):
        weights=np.maximum(1e-6,weights-step*((weights@hull-mem)@hull.T))
        weights/=weights.sum(-1,keepdims=True)
    yield weights
    # Marked events above training quantiles, exponential self and partner histories.
    dy=x.shape[-1]//2 if partner else x.shape[-1]
    projection=x[...,:dy]@c[:,:dy].T
    threshold=np.quantile(projection[:n],.90,axis=(0,1))
    rate=smooth((projection>threshold).astype(float),.24)
    if partner:
        peer=x[...,dy:]@c[:,dy:].T
        rate=np.concatenate([rate,smooth((peer>np.quantile(peer[:n],.90,axis=(0,1))).astype(float),.24)],axis=-1)
    a=rate[:n,:-1].reshape(-1,rate.shape[-1])
    events=(projection[:n,1:]>threshold).reshape(-1,k)
    excitation=np.maximum(0,np.linalg.solve(a.T@a+np.eye(a.shape[1]),a.T@events))
    yield np.concatenate([rate,np.log1p(rate@excitation)],axis=-1)
    yield motifs(x,k,n)

def tournament(y,u,oracle,check):
    n,nt,dim=y.shape
    train,dev=16,24
    assert n==40 and nt==64 and dim==6
    # Known prefix only. No centering on the session endpoint.
    def scale(x):
        return (x-x[:,:5].mean(1,keepdims=True))/np.maximum(.1,x[:train].std((0,1)))
    y=scale(y);u=scale(u)
    admissible=slice(5,nt-max(HORIZONS))
    size=len(y[0,admissible])
    def flat(x):return x[:,admissible].reshape(n*size,-1)
    tr=train*size
    goal=np.concatenate([y[:,5+h:nt-6+h] for h in HORIZONS],axis=2).reshape(n*size,-1)
    solo=flat(np.concatenate([y,trend(y)],axis=-1))
    coupled=np.column_stack([solo,flat(u)])
    base=solve(solo,goal,tr)
    scatter=base[:tr].reshape(-1,dim)
    df=max((3.,4.,6.,9.,15.,30.),key=lambda v:emission(scatter,v)(scatter).sum())
    def score(resid):
        a=resid.reshape(len(goal),3,dim)
        return np.stack([emission(r[:tr],df)(r).reshape(n,size).mean(1) for r in a.transpose(1,0,2)],axis=-1)
    controls=np.stack([score(goal-goal[:tr].mean(0)),score(base),score(solve(coupled,goal,tr)),score(solve(np.column_stack([coupled,flat(oracle)]),goal,tr))])
    bank=[]
    for pair,x,meter in [(False,y,solo),(True,np.concatenate([y,u],axis=2),coupled)]:
        choices=[]
        for k in RANKS:
            check()
            choices.append([score(solve(np.column_stack([meter,flat(z)]),goal,tr)) for z in heads(x,pair,k,train)])
        bank.extend(np.array(choices).transpose(1,0,2,3))
    scores=np.array(bank)
    selected=scores[:,:,train:dev,:].mean((2,3)).argmax(1)
    held=scores[np.arange(len(scores)),selected,dev:]
    return controls[:,dev:],held,np.asarray(RANKS)[selected],df
