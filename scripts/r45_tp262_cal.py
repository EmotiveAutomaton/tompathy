"""Prequential nuisance checks for compression, laughter and response order."""
import numpy as np
from r45_lock import seed

HOST="B"
NEEDS=()
def stat(x,y,z):
    # Whole sessions, two held arms of identical size. Small-sample cluster correction.
    n=x.shape[0]
    v=np.column_stack([np.ones(x.size),*[u.ravel() for u in z]])
    d=np.column_stack([x.ravel(),y.ravel()])
    a,b=(d-v@np.linalg.lstsq(v,d,rcond=None)[0]).T
    coef=a@b/max(a@a,1e-9)
    s=(a*(b-coef*a)).reshape(n,-1).sum(1)
    return coef, np.sqrt(n/(n-1)*(s@s))/max(a@a,1e-9)

def panel(arm,i):
    rng=np.random.default_rng(seed(f"TP262:{arm}:{i}"))
    shape=96,30
    a,b,c,e=rng.normal(size=(4,*shape))
    if arm=="compression":
        raw=b+.3*c
        # Topic jump changes word surprise, no actual compression. Add noisy estimates.
        x=.4*raw+a
        y=-.35*raw+.22*c+e
        controls=[raw,c]
    elif arm=="carry":
        standing=rng.normal(size=(shape[0],1))+b*.2
        x=standing+a
        y=standing+.2*c+e
        controls=[standing,c]
    else:
        mood=np.zeros_like(b)
        for t in range(1,shape[1]): mood[:,t]=.78*mood[:,t-1]+b[:,t]
        x=np.zeros_like(mood)
        fail=(mood>.0)&(a>-.5)
        x[:,2:]=fail[:,2:]&fail[:,1:-1]&fail[:,:-2]
        echo=c+.3*mood
        controls=[mood,echo]
        y=.6*mood+.45*echo+e
    out=[]
    for delta in (0.,.25):
        effect,se=stat(x,y+delta*x/x.std(),controls)
        out.append(int(effect>1.985*se))
    return out

def bank(check,start=0,stop=200):
    out={}
    for k in ["compression","carry","care"]:
        rows=[]
        for i in range(start,stop):
            if i%10==0:check()
            rows.append(panel(k,i))
        n,p=map(int,np.sum(rows,axis=0))
        out[k]=dict(false=n,planted=p,qualified=n<=.05*(stop-start))
    return dict(eligible=any(x['qualified'] for x in out.values()),arms=out,perArm=stop-start)
def run(w,root,check):return bank(check)
