"""Train-only, order-free candidate directions and persistence for Round 50."""
import numpy as np
from scipy.special import logsumexp, softmax
from scipy.spatial.distance import cdist
from r49_rays import spa, xray, minimum_volume, archetypes, unit, lift, unlift

SIZES=(6,8,10,11,12,13,14,16,18)
METHODS=("sisal","affine-spa","xray","pcha","time-contrast","permutation-contrast",
         "tonic-nmf","l1","vmf","dtm-persistence")


def temporal(z,part,rng):
    """Contrasts are fitted in chronological order without spanning clips."""
    if len(z)!=len(part):
        raise ValueError("temporal partition")
    block=np.arange(len(z))//4
    boundary=np.r_[True, (part[1:]!=part[:-1]) | (block[1:]!=block[:-1])]
    _,label=np.unique(np.cumsum(boundary),return_inverse=True)
    features=np.tanh(z@rng.normal(size=(z.shape[1],48))/np.sqrt(z.shape[1]))
    m=np.zeros((label.max()+1,48))
    np.add.at(m,label,features)
    m/=np.bincount(label)[:,None]
    # One-hot time-block regression with a ridge prior.
    w=np.linalg.solve(features.T@features+5*np.eye(48),m.T)
    u,s,_=np.linalg.svd(w,full_matrices=False)
    tcl=features@(u[:,:18]*s[:18])
    valid=np.flatnonzero(part[1:]==part[:-1])+1
    if len(valid)<36:
        raise ValueError("missing contiguous quarters")
    prev=features[valid-1]
    this=features[valid]
    pairs=np.vstack([prev*this,prev*this[rng.permutation(len(valid))]])
    y=np.repeat([1.,0.],len(valid))
    b=np.zeros(pairs.shape[1])
    for _ in range(7):
        p=1/(1+np.exp(-np.clip(pairs@b,-30,30)))
        b+=np.linalg.solve((pairs.T*(p*(1-p)))@pairs+np.eye(len(b)),
                           pairs.T@(y-p)-b)
    pcl=features*np.sqrt(np.abs(b)+1e-9)
    return tcl,pcl


def persistence(x,k):
    """DTM landmark Rips filtration through triangles, over F2."""
    d=cdist(x,x)
    mass=np.sqrt(np.mean(np.partition(d,k,axis=1)[:,:k+1]**2,axis=1))
    # Densest landmark then uncovered low-mass regions. No fitted dictionary.
    chosen=[int(mass.argmin())]
    for _ in range(19):
        score=d[chosen].min(0)/(mass+1e-9)
        score[chosen]=-1
        chosen.append(int(np.argmax(score)))
    edges=d[np.ix_(chosen,chosen)]
    height=mass[chosen]
    edges=np.maximum(edges,np.maximum.outer(height,height))
    cells=[(height[i],0,(i,)) for i in range(20)]
    for i in range(20):
        for j in range(i):
            cells.append((edges[i,j],1,(j,i)))
            for l in range(j):
                cells.append((max(edges[i,j],edges[l,i],edges[l,j]),2,(l,j,i)))
    cells.sort()
    indices={}
    pivots={}
    lifetime=[[],[]]
    for idx,(death,dimension,key) in enumerate(cells):
        indices[key]=idx
        if not dimension:
            continue
        mask=sum(1<<indices[key[:u]+key[u+1:]] for u in range(len(key)))
        while mask:
            tip=mask.bit_length()-1
            if tip not in pivots:
                pivots[tip]=mask
                lifetime[dimension-1].append(death-cells[tip][0])
                break
            mask^=pivots[tip]
    return [float(sum(v)) for v in lifetime]


def preconditioned(x,k):
    _,s,vt=np.linalg.svd(x-x.mean(0),full_matrices=False)
    z=(x-x.mean(0))@vt[:k-1].T/np.maximum(s[:k-1],1e-8)
    selected=spa(z,k,True)
    return x[cdist(selected,z).argmin(1)]


def factor(x,k):
    rays=unit(spa(x,k,True))
    code=np.zeros((len(x),k))
    for _ in range(24):
        step=1/(np.linalg.norm(rays,2)**2+1e-9)
        code=np.maximum(0,code+step*((x-code@rays)@rays.T-.08))
        rays=unit(rays+(code.T@(x-code@rays))/(np.linalg.norm(code,2)**2+1e-9))
    return rays


def tonic(x,k,rest):
    # Nonnegative amounts relative to a fitted positive resting activation.
    v=lift(x)
    rays=lift(unit(spa(x,k,True)))
    origin=lift(rest[None,:])
    w=np.full((len(x),k),1/k)
    eps=np.full((1,k),.05)
    for _ in range(20):
        step=1/(np.linalg.norm(rays,2)**2+1e-9)
        eps=np.maximum(0,eps+step*(origin-eps@rays)@rays.T)
        w=np.maximum(0,w+step*(v-origin-(w-eps)@rays)@rays.T)
        a=np.vstack([w-eps,eps])
        b=np.vstack([v-origin,origin])
        rays=np.maximum(0,rays+(a.T@(b-a@rays))/(np.linalg.norm(a,2)**2+1e-9))
    return unlift(rays)


def directional(x,k,space):
    y=unit(space)
    mu=unit(spa(y,k,True))
    for _ in range(15):
        prob=softmax(16*y@mu.T,axis=1)
        mu=unit(prob.T@y)
    return prob.T@x


def search(train,part,burst,tune,rng,check,*,retain=None):
    mu=train.mean(0)
    scale=np.maximum(train.std(0),1e-8)
    z=(train-mu)/scale
    a,b=temporal(z,part,rng)
    order=np.argsort(burst,kind="stable")
    mask=order[-int(np.ceil(.30*len(order))):]
    rest=z[order[:max(1,len(order)//10)]].mean(0)
    x=z[mask]
    valid=unit((tune-mu)/scale)
    grid=[]
    winner=None
    for k in SIZES:
        check()
        for name in METHODS:
            if retain is not None and (k,name) not in retain:
                continue
            if name=="dtm-persistence":
                grid.append([k,name,persistence(unit(x),k)])
                continue
            try:
                raw={"sisal":minimum_volume,"affine-spa":preconditioned,
                     "pcha":archetypes,"xray":xray,"tonic-nmf":lambda x,k:tonic(x,k,rest),
                     "l1":factor,"vmf":lambda x,k:directional(x,k,x),
                     "time-contrast":lambda x,k:directional(x,k,a[mask]),
                     "permutation-contrast":lambda x,k:directional(x,k,b[mask])}[name](x,k)
                rays=unit(raw)
                if not np.isfinite(rays).all() or np.linalg.cond(rays[:-1]-rays[-1])>1e5:
                    raise np.linalg.LinAlgError
            except np.linalg.LinAlgError:
                grid.append([k,name,"singular"])
                continue
            scores=valid@rays.T
            if len(np.unique(scores.argmax(1)))<k:
                grid.append([k,name,"unrepresented"])
                continue
            # A compatible chord should not have to buy another ray. Use all
            # unordered pairs and split, rather than duplicate, prior mass.
            left,right=np.triu_indices(k,1)
            lengths=np.linalg.norm(rays[left]+rays[right],axis=1).clip(1e-9)
            chords=(scores[:,left]+scores[:,right])/lengths
            single=logsumexp(24*scores,axis=1)+np.log(.70/k)
            paired=logsumexp(24*chords,axis=1)+np.log(.30/len(left))
            skill=float(np.logaddexp(single,paired).mean())
            grid.append([k,name,skill])
            if winner is None or skill>winner[0]:
                winner=skill,name,rays
    assert len(grid)==(90 if retain is None else len(retain))
    return winner,mu,scale,grid
