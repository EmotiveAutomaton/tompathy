"""OC. Test support on untouched ticks in fixed simplex coordinates."""
import hashlib
import numpy as np
from pathlib import Path
from scipy.linalg import helmert
from scipy.special import softmax
import word_table_lane as lane
from r49_lock import seed


def statistics(p):
    x=np.asarray(p,dtype=float)
    if not (x.ndim==3 and x.shape[2]%2==0 and np.all(x>0) and np.allclose(x.sum(-1),1)):
        raise ValueError("positive simplex arrays required")
    k=x.shape[-1]
    cosine=(x.max(-1)/np.linalg.norm(x,axis=-1)).mean(-1)
    nearest=np.argpartition(-x,1,axis=2)[:,:,:2]
    d=np.abs(nearest[:,:,1]-nearest[:,:,0])
    arc=np.minimum(d,k-d)
    void=np.log2((.5+(arc==1).sum(1)/2)/(.5+(arc==k//2).sum(1)))
    on=x>.15
    rate=on.mean(1)
    prob=np.zeros((len(x),3))
    prob[:,0]=1
    for j in range(k):
        prob=prob*(1-rate[:,j,None])+np.pad(prob[:,:2],((0,0),(1,0)))*rate[:,j,None]
    excess=(on.sum(-1)>=3).mean(1)-(1-prob.sum(1))
    return np.stack((cosine,void,-excess),axis=1)


def support(train,test,gen,n=25):
    k=train.shape[1]
    h=helmert(k)
    z=np.log(train)@h.T
    cov=np.cov(z,rowvar=False)
    if np.linalg.matrix_rank(cov)!=k-1:
        raise ValueError("singular continuous rival")
    clouds=gen.normal(size=(n,len(test),k-1))@np.linalg.cholesky(cov).T+z.mean(0)
    x=statistics(np.concatenate((test[None,:,:],softmax(clouds@h,axis=2))))
    threshold=np.quantile(x[1:],.95,axis=0)
    return dict(call=bool((x[0]>threshold).all() and x[0,1]>.35),
                stats=x[0].tolist(),ref=threshold.tolist())


def world(i,planted):
    gen=np.random.default_rng(seed(f"TP287-supportgate-cal:{i}:{int(planted)}"))
    k=12
    h=helmert(k)
    offsets=gen.normal(0,.22,(12,11))
    def ticks(n):
        sentence=offsets[gen.integers(12,size=n)]
        noise=gen.normal(0,1,(n,k-1))
        if not planted:
            return softmax((noise+sentence)@h,axis=1)
        logits=(.20*noise+sentence)@h
        main=gen.integers(k,size=n)
        other=(main+gen.choice([-1,1],size=n))%k
        logits[np.arange(n),main]+=5.0
        logits[np.arange(n),other]+=np.where(gen.random(n)<.3,4.6,1.2)
        return softmax(logits,axis=1)
    train=ticks(1152)
    test=ticks(576)
    # Only train can orient the rays. The known opposition geometry is cyclic.
    orientation=int(np.argmax(train.max(0)))
    return support(np.roll(train,-orientation,axis=1),np.roll(test,-orientation,axis=1),gen)


def calibrate(root,check):
    out=Path(__file__).resolve().parent.parent
    bank=root/"support-bank"
    bank.mkdir(exist_ok=True)
    meta=lane.pin(Path(__file__))
    rows=[]
    chain=[]
    for i in range(200):
        check()
        f=bank/f"{i:03}.json"
        if not f.exists():
            lane.write(f,dict(index=i,operator=meta,null=world(i,False),planted=world(i,True)))
        v=lane.read(f)
        assert v["operator"]==meta and v["index"]==i
        rows.append(v)
        chain.append(lane.pin(f))
        if i%10==9:
            lane.write(out/"progress.json",dict(unit="TP287-supportgate-cal",done=i+1,total=200))
    false=sum(a["null"]["call"] for a in rows)
    recovered=sum(a["planted"]["call"] for a in rows)
    return dict(panels=200,null=false,planted=recovered,continuous=25,unselected=576,
                passed=false<=10 and recovered>=185,bank=hashlib.sha256("".join(chain).encode()).hexdigest())
