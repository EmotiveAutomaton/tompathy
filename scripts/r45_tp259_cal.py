"""Voice nuisance calibration. No participant data or identities."""
import numpy as np
from r45_lock import seed
from r45_stats import compare
import word_table_lane as lane

HOST="W"
NEEDS=("TP259-bind",)

def center(x,sid):
    _,idx=np.unique(sid,return_inverse=True)
    tot=np.zeros((idx.max()+1,x.shape[1]))
    np.add.at(tot,idx,x)
    return x-(tot/np.bincount(idx)[:,None])[idx]

def score(x,v,pol,y,fold):
    # OOF Gaussian scores with nuisance directions fitted only in training.
    gain=np.zeros(len(y))
    for f in np.unique(fold):
        t=fold!=f
        def scale(a):return (a-a[t].mean(0))/np.maximum(a[t].std(0),1e-6)
        a=scale(x)
        z=scale(v)
        r=z-a@np.linalg.lstsq(a[t],z[t],rcond=1.e-6)[0]
        a=np.column_stack([np.ones(len(x)),a])
        raw=np.column_stack([r,pol[:,None]*r])
        dx=np.column_stack([a,raw])
        for sign,h in [(-1,a),(1,dx)]:
            penalty=np.ones(h.shape[1])*max(1,t.sum()*.05)
            penalty[0]=0.
            penalty[a.shape[1]:]=t.sum()*.35
            coeff=np.linalg.solve(h[t].T@h[t]+np.diag(penalty),h[t].T@y[t])
            err=(y-h@coeff)**2
            var=max(1e-8,err[t].mean())
            gain[~t]-=.5*sign*(np.log(var)+err[~t]/var)
    return gain

def panel(kind,i):
    rng=np.random.default_rng(seed(f"259:{kind}:{i}"))
    # 132 simulated speakers, 27 connected groups, repeated measurements.
    sp=np.repeat(np.arange(132),5)
    g=sp%27
    n=len(g)
    fold=(rng.permutation(27)%5)[g]
    nu=rng.integers(0,2,size=132)[sp]
    x=rng.normal(size=(n,12))
    surprise=x[:,0]
    room=rng.binomial(1,.18+.52*nu)
    um=(rng.random(n)<(.1+.2*nu)).astype(float)
    pause=.5*surprise+.1*x[:,1]+rng.normal(size=n)
    x[:,2]=pause
    z=rng.normal(size=(n,26))
    z[:,0]=12*np.log2(np.where(nu,220.,110.)/110.)+z[:,0]
    z[:,1]+=nu*20
    z[:,2]+=.3*surprise
    z=center(z,sp)
    if kind=='pause':
        # Within-speaker target and interaction with objective floor indicator.
        base=np.column_stack([surprise,x[:,1],room,um])
        add=(room*um)[:,None]
        gain=score(center(base,sp),center(add,sp),np.zeros(n),center(pause[:,None],sp).ravel(),fold)
        return [call(gain,g,i,kind)]
    pol=(x[:,3]>.43).astype(float)
    effect=(z[:,0]-z[:,3]+z[:,4]-z[:,5])*(1+pol)
    effect/=effect.std()
    y=.4*surprise+.6*x[:,3]+.1*pause+rng.normal(size=n)*.65
    return [call(score(x,z,pol,y+d*effect,fold),g,i,kind) for d in ((.10,.25,.40) if kind=='plant' else (0.,))]
def call(gain,g,i,kind):
    z,d=compare(gain,g,f"259:draw:{kind}:{i}")
    return int(z[0]>=.005 and np.quantile(d,.025)>0)
def run(w,root,check):
    res={}
    for kind,n in [('transcript',100),('pause',100),('plant',200)]:
        a=[]
        for i in range(n):
            if i%4==0:check()
            a.append(panel(kind,i))
        lane.write(root/f"259-{kind}.json",a)
        res[kind]=np.sum(a,axis=0).tolist()
    p=res['plant']
    return dict(eligible=max(res['transcript']+res['pause'])<=5 and p==sorted(p) and p[1]>=160,counts=res,nullSize=100,plantSize=200,components=27,syntheticSpeakers=132,rows=660,folds=5,draws=2000)
