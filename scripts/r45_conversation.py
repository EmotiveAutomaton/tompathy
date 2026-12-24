"""Frozen grouped prediction and slope summaries."""
import numpy as np
import re
from r45_lock import seed
from r45_stats import fit,compare,interval

def contrast(rows,label,binary=True):
    groups=np.array([q[0] for q in rows])
    if len(set(groups))<11:return dict(eligible=False)
    x=np.array([q[1:] for q in rows],float)
    y=x[:,0]
    a=x[:,1:]
    if not np.isfinite(x).all():raise ValueError("Nonfinite predictor")
    for v in (y,a[:,-1]):
        if len(set(v))<=2 and (len(set(v))!=2 or min(len(set(groups[v==q])) for q in set(v))<11):return dict(eligible=False)
    f=np.array([seed(f"{label}:{g}")%5 for g in groups])
    if len(set(f))!=5:return dict(eligible=False)
    obs=np.empty((len(y),2))
    for j in range(5):
        tr=f!=j
        held=~tr
        s=(a-a[tr].mean(0))/np.maximum(1e-6,a[tr].std(0))
        s=np.column_stack([np.ones(len(s)),s])
        ll=[]
        for z in (s[:,:-1],s):
            coef=fit(z[tr],y[tr],binary)
            score=z[held]@coef
            if binary:loss=y[held]*score-np.logaddexp(0,score)
            else:
                var=max(1e-6,((y[tr]-z[tr]@coef)**2).mean())
                loss=-.5*(np.log(2*np.pi*var)+(y[held]-score)**2/var)
            ll.append(loss)
        obs[held,0]=ll[1]-ll[0]
        # Partial covariance and predictor variance using out-of-fold nuisance predictions.
        partial=[]
        for var in (y,s[:,-1]):
            v=(var-var[tr].mean())/max(1e-6,var[tr].std())
            p=s[:,:-1]
            partial.append(v[held]-p[held]@fit(p[tr],v[tr],False))
        obs[held,1]=partial[0]*partial[1]
        if j==0:den=np.zeros(len(x))
        den[held]=partial[1]**2
    m,draws=compare(np.column_stack([obs,den]),groups,label)
    if m[2]<1e-8 or min(draws[:,2])<1e-8:return dict(eligible=False)
    m[1]/=m[2]
    draws[:,1]/=draws[:,2]
    bounds,_=interval(m,draws)
    return dict(eligible=True,n=len(rows),clusters=len(set(groups)),estimate=m[:2].tolist(),interval=bounds[:,:2].T.tolist())

DISTRESS=r"\b(?:sad|sadness|depress\w*|alone|hopeless|lost|hurt\w*|lonely|miserable|unhappy|scared|afraid|anxious|upset|terrible|awful|worried|worry\w*|struggl\w*|cry\w*)\b"
CARE=r"\b(?:sorry|understand|here for you|support|feel for you|hear you|difficult|must be hard|tough|painful|care about|sympath\w*|hang in there)\b"
UNRESOLVED=r"\b(?:still|can.t|cannot|unable|doesn.t|don.t|won.t|impossible|not sure|hard|difficult|problem|but|nothing)\b"
def social(records,tag):
    rx=lambda rule,t:int(bool(re.search(rule,t,re.I)))
    patterns=[[],[]]
    for group,dialog in records.items():
        roles=[a for a,_ in dialog]
        last=0
        for j in range(len(roles)-3):
            if roles[j:j+4]!=[0,1,0,1]:continue
            a,b,c,d=[t for _,t in dialog[j:j+4]]
            if not all([a,b,c,d]):continue
            size=lambda t:np.log1p(len(t.split()))
            sad=rx(DISTRESS,a)
            distress=rx(DISTRESS,b)
            care=rx(CARE,b)
            patterns[0].append((group,care,last,size(a),sad))
            if sad and care:
                patterns[1].append((group,rx(DISTRESS,d),last,distress,size(a),size(b),size(c),rx(UNRESOLVED+'|'+DISTRESS,c)))
            last=distress
    return {k:contrast(rows,tag+k) for k,rows in zip(('support','continued'),patterns)}
