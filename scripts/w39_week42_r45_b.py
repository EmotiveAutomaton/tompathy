"""December 18, B. Row-conditional log-linear fits with profiled row intercepts."""
import numpy as np
from scipy.optimize import minimize
from scipy.special import softmax, xlogy
from scipy.spatial.distance import pdist

COUNTS = np.array([[342,195,141,137,250],[328,71,144,136,386],[506,58,106,202,208],
                   [249,127,163,299,214],[222,167,180,191,276],[200,185,163,151,346],
                   [117,10,57,651,219]])
NORM = np.array([[2.93,6.14,3.32],[2.50,5.93,5.14],[2.40,2.81,3.84],[3.32,5.,4.84],
                 [2.62,5.40,5.21],[2.29,4.48,4.35],[8.21,5.55,7.]])
MODELS = ("0","b1","b2","c","c3")


def fit45(y, key, start=None):
    n,m=y.shape
    tot=y.sum(axis=1,keepdims=True)
    free=key in ("b1","b2","b3")
    k={"b1":1,"b2":2,"b3":3,"c":2,"c3":3,"0":0}[key]
    x=NORM[:n,:k]
    if not free:
        x=np.linalg.qr(x-x.mean(0))[0]*np.sqrt(n)
    base=np.log(y.sum(0)/y.sum())
    if free:
        l=np.log(np.maximum(y,1e-12))
        l-=l.mean(0)
        u,s,v=np.linalg.svd(l-l.mean(1,keepdims=True),full_matrices=False)
        x=u[:,:k]*np.sqrt(s[:k])
        b=v[:k]*np.sqrt(s[:k,None])
        if start is not None:
            x,b=start.normal(size=x.shape)*.5,start.normal(size=b.shape)*.5
    else:
        b=np.zeros((k,m))

    def value(t,report=False):
        a=t[:m]
        h=t[m:m+k*m].reshape(k,m)
        f=t[m+k*m:].reshape(n,k) if free else x
        p=softmax(a+f@h,axis=1)
        mu=p*tot
        if report:
            return mu,f,h
        g=mu-y
        grad=[g.sum(0),(f.T@g).ravel()]
        if free:
            grad.append((g@h.T).ravel())
        return -np.sum(xlogy(y,p)),np.concatenate(grad)
    init=np.r_[base,b.ravel(),x.ravel() if free else []]
    res=minimize(value,init,jac=True,method='L-BFGS-B',options={'maxiter':1500,'ftol':1e-14,'gtol':1e-8,'maxls':50})
    mu,f,h=value(res.x,True)
    if not np.isfinite(mu).all() or np.max(np.abs(res.jac))>.01:
        raise ValueError("unresolved fit "+key)
    dev=max(0.,float(2*np.sum(xlogy(y,y/mu))))
    df=(n-1-k)*(m-1-k) if free else (n-1-k)*(m-1)
    result=dict(dev=dev,df=df)
    if key=="b2":
        weights=tot/tot.sum()
        centered=f@h
        centered-=centered.mean(axis=1,keepdims=True)
        centered-=np.sum(centered*weights,axis=0)
        u=np.linalg.svd(centered*np.sqrt(weights),full_matrices=False)[0][:,:2]
        coords=u/np.sqrt(weights)
        coords*=np.where(coords[:1]<0,-1,1)
        result.update(scores=coords.tolist(),distance=float(pdist(coords)[0]/pdist(coords).mean()))
    if key in ("c","c3"):
        chi=(y-mu)**2/mu
        result["fearAnger"]=float(chi[:2].sum()/chi.sum()) if chi.sum()>1e-16 else None
    return result,mu/tot


def fits45(y):
    fits={k:fit45(y,k) for k in MODELS}
    a,b,d,e,f=[fits[k][0]["dev"] for k in MODELS]
    if min(a-b,b-d,e-d,e-f)<-1e-6:
        raise ValueError("Deviance ordering")
    return fits


def answer_unit(w,root,check,name):
    if not name.startswith("TP206-"):
        return later45(w,root,check,name)
    start=time.monotonic()
    rng=np.random.default_rng(0)
    if name=="TP206-check":
        x=np.arange(6)[:,None]
        y=1000*softmax(x@np.linspace(-.4,.4,5)[None,:],axis=1)
        fixed=1000*softmax(NORM[:6,:2]@rng.normal(size=(2,5))*.25,axis=1)
        tests=[fit45(y,k)[0]["dev"] for k in ("b1","b2")]+[fit45(fixed,"c")[0]["dev"]]
        if max(tests)>=1e-6:
            raise ValueError("Fixture")
        spreads={}
        for n in [6,7]:
            fits45(COUNTS[:n])
            for k in ["b1","b2"]:
                check()
                spread=np.ptp([fit45(COUNTS[:n],k,rng)[0]["dev"] for _ in range(20)])
                spreads[str(n)+k]=float(spread)
        return dict(tests=tests,spreads=spreads,passed=max(spreads.values())<=1e-4,seconds=time.monotonic()-start)
    if not json.loads((root/'TP206-check.json').read_bytes())['result']['passed']:
        raise ValueError("Acceptance closed")
    y=COUNTS[:7 if name=='TP206-joy' else 6]
    fits=fits45(y) if name!='TP206-made' else None
    if fits is None:
        saved=json.loads((root/'TP206-fits.json').read_bytes())['result']
        fits={k:(saved['fits'][k],np.array(saved['probabilities'][k])) for k in MODELS}
    rows={k:item[0] for k,item in fits.items()}
    result=dict(fits=rows)
    if name=='TP206-fits':
        result['probabilities']={k:p.tolist() for k,(_,p) in fits.items()}
    else:
        for k,(row,p) in fits.items():
            dev=[]
            for i in range(300):
                if i%10==0:
                    check()
                made=np.array([rng.multinomial(t,probs) for t,probs in zip(y.sum(1),p)])
                dev.append(fit45(made,k)[0]["dev"])
            row.update(below=int((np.array(dev)<row['dev']).sum()),band=np.quantile(dev,[.025,.975]).tolist())
    result['seconds']=time.monotonic()-start
    return result
