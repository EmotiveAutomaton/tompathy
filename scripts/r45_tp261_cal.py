"""Dec23a blind synthetic gate and durable rank selection. No source reader in this unit."""
import hashlib
from pathlib import Path
import time
import numpy as np
import word_table_lane as lane
import r45_dynamics as m
from r45_lock import seed

HOST="B"
NEEDS=("TP261-bind",)
NAMES=[mode+"_"+name for mode in ("solo","dyad") for name in m.FAMILIES]

def evaluate(kind,k,i,dose,check):
    start=time.perf_counter()
    y,u,truth=m.made(kind,k,i,dose)
    ref,test,ranks,df=m.tournament(y,u,truth,check)
    rng=np.random.default_rng(seed(f"TP261-ci:{kind}:{k}:{i}"))
    wt=rng.multinomial(16,np.full(16,1/16),size=2000)/16
    both=np.concatenate((test,ref[3:4]),axis=0)
    delta=(both[:,None]-ref[None,1:3]).mean(-1)
    boot=delta@wt.T
    low=np.quantile(boot,.025,axis=-1)
    means=delta.mean(-1)
    ok=(low>0)&(means>=.005)
    call=ok[:,0] & (ok[:,1] | (np.arange(13)<6))
    assert np.isfinite(boot).all()
    return dict(rank=ranks.tolist(),call=call.astype(int).tolist(),gain=means.tolist(),low=low.tolist(),df=df,seconds=time.perf_counter()-start)

def run(w,root,check):
    check()
    # Excluded deterministic fixture checks normalized tails and future isolation.
    from scipy.stats import multivariate_t
    y,u,_=m.made("plant",4,100001,1.)
    z=y.copy()
    z[16:,45:]+=50
    assert np.array_equal(m.trend(y)[:,:45],m.trend(z)[:,:45])
    for a,b in zip(m.heads(y,partner=False,k=4,n=16),m.heads(z,partner=False,k=4,n=16),strict=True):
        assert np.allclose(a[:,:45],b[:,:45],rtol=0,atol=1e-10)
    x=np.zeros((26,6))
    assert np.allclose(m.emission(x,6)(x),multivariate_t.logpdf(x,shape=1e-5*np.eye(6),df=6))
    p=root/"cal-261"
    p.mkdir(exist_ok=True)
    pin=lane.pin(Path(m.__file__))
    driver=lane.pin(Path(__file__))
    out={}
    groups=[("plant",k,d) for k in (4,8,12) for d in (.5,1.,2.)]+[(r,0,0.) for r in ("drift","shot","echo")]
    receipts=[]
    started=time.time()
    for kind,k,dose in groups:
        tag=f"{kind}-{k}-{dose}"
        saved=[]
        for i in range(100):
            check()
            f=p/f"{tag}-{i:03}.json"
            if not f.exists():
                obs=evaluate(kind,k,i,dose,check)
                lane.write(f,dict(operator=pin,driver=driver,tag=tag,panel=i,value=obs))
            a=lane.read(f)
            assert (a['operator'],a['driver'],a['tag'],a['panel'])==(pin,driver,tag,i)
            saved.append(a['value'])
            receipts.append(lane.pin(f))
            lane.write(root/'TP261-progress.json',dict(tag=tag,done=len(receipts),panels=1200,lastSeconds=a['value']['seconds'],elapsed=time.time()-started))
        calls=np.array([r['call'] for r in saved])
        ranks=np.array([r['rank'] for r in saved])
        out[tag]=dict(calls=calls.sum(0).tolist(),sentinel=calls[:20].sum(0).tolist(),
            hit=(abs(ranks-k)<=2).sum(0).tolist(),signedMedian=np.median(ranks-k,axis=0).tolist(),
            meanGain=np.mean([r["gain"] for r in saved],axis=0).tolist())
    summary={}
    for j,method in enumerate(NAMES):
        passed=True
        for k in (4,8,12):
            low,mid,hi=[out[f"plant-{k}-{d}"] for d in (.5,1.,2.)]
            passed &= low['calls'][j]<=mid['calls'][j]<=hi['calls'][j] and hi['calls'][j]>=80 and hi['sentinel'][j]>=16 and hi['hit'][j]>=80 and hi['signedMedian'][j]==0 and hi['calls'][12]>=80
        null=[out[f"{kind}-0-0.0"]['calls'][j] for kind in ("drift","shot","echo")]
        summary[method]=dict(positive=passed,null=null,passes=passed and max(null)<=10 and sum(null)<=24)
    return dict(eligible=any(v['passes'] for k,v in summary.items() if k.startswith('dyad')),methods=summary,bank=out,order=NAMES+['oracle'],operator=pin,receipts=hashlib.sha256(''.join(receipts).encode()).hexdigest())
