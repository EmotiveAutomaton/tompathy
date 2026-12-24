"""TP258. A training-only projection and a distinct validation environment."""
import numpy as np
from r45_lock import seed
import word_table_lane as lane

HOST="W"
NEEDS=("TP258-bind",)
GRID=10.**np.arange(-1,5)

def family(x,y,train,rank=None):
    z=x[train]
    d,v=np.linalg.eigh(z.T@z)
    take=np.argsort(d)[::-1][:rank]
    a=v[:,take]
    co=a@((a.T@(z.T@y[train]))[:,None]/(np.maximum(0,d[take,None])+GRID))
    return x@co,co

def select(pred,y,tr,va,te):
    err=y[:,None]-pred
    j=np.mean(err[va]**2,axis=0).argmin()
    v=max(np.mean(err[tr,j]**2),1.e-8)
    return -.5*(np.log(2*np.pi*v)+err[te,j]**2/v),int(j)

def evaluate(g,x,y,tr,va,te):
    g=g-g[tr].mean(0)
    x=x-x[tr].mean(0)
    y=y-y[tr].mean()
    residual=x-g@np.linalg.lstsq(g[tr],x[tr],rcond=None)[0]
    cross=np.abs(g[tr].T@residual[tr]).max()/tr.sum()
    assert cross<1e-8
    pg,cg=family(g,y,tr)
    pr,_=family(residual,y,tr)
    hybrid=(pg[:,:,None]+pr[:,None,:]).reshape(len(g),-1)
    gold,j=select(pg,y,tr,va,te)
    mixed,k=select(hybrid,y,tr,va,te)
    black,_=select(family(x,y,tr)[0],y,tr,va,te)
    small,_=select(family(x,y,tr,38)[0],y,tr,va,te)
    a,b=divmod(k,len(GRID))
    shifted=g[te].copy()
    shifted[:,0]+=1
    delta=shifted@cg[:,a]+pr[te,b]-hybrid[te,k]
    err=np.max(abs(delta-cg[0,a]))
    return np.array([gold,black,mixed,small]),float(cross),float(err),int(b)

def panel(world,i):
    rng=np.random.default_rng(seed(f"258:{world}:{i}"))
    # The second source environment has no shortcut. Never tune to the reversed target.
    n=3600
    ix=np.arange(n)
    tr=ix<2000
    va=(ix>=2000)&(ix<2600)
    te=ix>=2600
    g=rng.normal(size=(n,38))
    r=rng.normal(size=(n,50))
    latent=g[:,0]*.5+g[:,1]*.4-g[:,2]*.3
    noise=rng.normal(size=n)*.7
    beta=rng.normal(size=50)
    dark=r@beta/np.linalg.norm(beta)
    ys=[]
    for d in ([.1,.25,.4] if world=="plant" else [0.]):
        y=latent+noise+d*dark
        z=r.copy()
        if world=="shift":
            # One random rotated topic axis embedded in 50 nuisance dimensions.
            rho=np.where(tr,.35,np.where(va,0,-.15))
            z[:,0]=rho*y+np.sqrt(1-rho**2)*z[:,0]
        x=np.column_stack([g,z])
        ll,c,e,b=evaluate(g,x,y,tr,va,te)
        gl,full,hy,low=ll.mean(1)
        ys.append(dict(gains=[full-gl,hy-gl,gl-full,hy-full,low-gl],cov=c,clamp=e,ridge=b))
    return ys

def run(w,root,check):
    vals={}
    for world in ['glass','shift','plant']:
        scores=[]
        for i in range(100):
            if i%3==0: check()
            scores.append(panel(world,i))
        vals[world]=scores
        lane.write(root/f"258-{world}.json",scores)
    gain=lambda k:np.array([[x["gains"] for x in row] for row in vals[k]])
    null=(gain("glass")[:,0,:2]>=.005).sum(0).tolist()
    shift=int((gain("shift")[:,0,2:4]>=.005).all(1).sum())
    plants=(gain("plant")[:,:,1]>=.005).sum(0).tolist()
    first=int((gain("plant")[:20,1,1]>=.005).sum())
    flat=[x for rows in vals.values() for row in rows for x in row]
    clamp=max(x['clamp'] for x in flat)
    return dict(eligible=max(null)<=10 and shift>=80 and first>=16 and plants[1]>=80 and plants==sorted(plants) and clamp<1e-6,null=null,shiftBoth=shift,recovery=plants,first20=first,largestClampError=clamp,maxTrainCovariance=max(x['cov'] for x in flat),panelsPerWorld=100,train=2000,validation=600,target=1000,meanGain={k:gain(k).mean(0).tolist() for k in vals},order=['full-glass','hybrid-glass','glass-full','hybrid-full','rank38-glass'])
