"""TP203. Cross-fitted event corners and respondent-resampled, within-feeling ranks."""
import numpy as np
from scipy.spatial.distance import cdist
from scipy.stats import rankdata
from w39_week42_r45 import rowdata, first, second, half_mask
import word_table_lane as lane
from w39_leg40 import write

ZERO_VALID = set("ERGO TROPHO TEMPER EXPRES MOVE EXP1 EXP2 EXP10 PARAL VERBAL NEUTRO".split())
CELLS = ['independent','near','radial',.05,.10,.20,.30]


def encode(data):
    # No attribution of a numeric order. Missing contributes the zero-centred mean.
    out=[]
    for key, values in sorted(data.items()):
        if key in ('INTS','EMOT'):continue
        x=values.astype(int)
        active=x>=(0 if key in ZERO_VALID else 1)
        u=x[active,None]==np.unique(x[active])
        z=np.zeros((len(x),u.shape[1]))
        sd=u.std(0)
        z[active]=(u-u.mean(0))/np.where(sd==0,1.,sd)
        out.append(z)
    return np.hstack(out)


def distances(x,f,who,metric):
    ans=np.empty((len(x),2))
    kinds=np.unique(f)
    for fold in np.array_split(np.random.default_rng(0).permutation(np.unique(who)),5):
        test=np.isin(who,fold)
        means=np.stack([x[(f==k)&~test].mean(0) for k in kinds])
        d=cdist(x[test],means,metric)
        own=d[np.arange(test.sum()),np.searchsorted(kinds,f[test])]
        ans[test]=np.column_stack((-own,(d.sum(1)-own)/(len(kinds)-1)))
    assert np.isfinite(ans).all()
    return ans


def residual(y,controls):
    c=np.column_stack([np.ones(len(y)),controls])
    return y-c@np.linalg.lstsq(c,y,rcond=None)[0]


def link(a,method):
    # y, far, own, optional log length. Re-rank after each person draw.
    if method=='residual':
        a=a.copy()
        a[:,1]=residual(a[:,1],a[:,2:])
    if method=='ranks':
        a=a.copy()
        a[:,1:3]=rankdata(a[:,1:3],axis=0)
    z=rankdata(a,axis=0)
    x,y=residual(z[:,:2],z[:,2:]).T
    return float((x@y)/np.sqrt((x@x)*(y@y)))


def evaluate(a,f,method):
    return sum(link(a[f==k],method)*np.count_nonzero(f==k) for k in np.unique(f))/len(a)


def standardized(x):
    return (x-x.mean())/x.std()


def made(data,f,who,y,seed):
    rng=np.random.default_rng(seed)
    simulated={k:np.empty_like(z) for k,z in data.items() if k not in ('INTS','EMOT')}
    groups=[np.flatnonzero(f==k) for k in np.unique(f)]
    for use in groups:
        for k in simulated:simulated[k][use]=rng.choice(data[k][use],len(use))
    matrix=encode(simulated)
    own,far=distances(matrix,f,who,'euclidean').T
    radius=np.linalg.norm(matrix-matrix.mean(0),axis=1)
    rows=np.full((len(y),len(CELLS)),np.nan)
    for ix in groups:
        u=ix[np.isfinite(y[ix])]
        a=standardized(own[u])
        r=standardized(residual(far[u],a))
        noise=rng.normal(size=len(u))
        e=standardized(residual(noise,np.column_stack([a,r])))
        signals=[noise,.5*a+noise,.5*standardized(radius[u])+noise]
        signals.extend(g*r+np.sqrt(1-g*g)*e for g in CELLS[3:])
        for j,v in enumerate(signals):
            rows[u[np.argsort(v)],j]=np.sort(y[u])
    valid=np.isfinite(y)
    return [np.column_stack([v,far,own])[valid] for v in rows.T]


def calibrate(data,f,who,y,check,dest,deep=False):
    n=100 if deep else 20
    valid=np.isfinite(y)
    tables=[]
    for method in ('plain','ranks','residual'):
        results=[]
        for i in range(n):
            check()
            folder=dest.parent/'TP203-cal' if deep and i<20 else dest
            p=folder/'worlds'/f'{method}-{i}.json'
            if not p.exists():
                x=[evaluate(a,f[valid],method) for a in made(data,f,who,y,i)]
                assert np.isfinite(x).all()
                write(p,dict(method=method,seed=i,values=x))
            z=lane.read(p)
            assert z['method']==method and z['seed']==i
            results.append(z['values'])
        t=np.array(results)
        margin=float(max(np.quantile(t[:,:3],.95,axis=0)))
        if deep:
            prev=lane.read(dest.parent/'TP203-cal/result.json')
            margin=max(margin,prev['margin'])
        hits=(t>margin).sum(0).tolist()
        rises=hits[3:]==sorted(hits[3:]) and hits[-1]>hits[3]
        for j,k in enumerate(CELLS):
            tables.append([method,str(k),n,*np.quantile(t[:,j],[.025,.5,.95,.975]).tolist(),margin,hits[j]])
        if rises:break
    return dict(rows=tables,opened=rises,rises=rises,method=method,margin=margin,
                smallest=next((a for a,b in zip(CELLS[3:],hits[3:]) if b>=n*.8),None))


def table(a,f,who,method,check):
    good=np.isfinite(a).all(1)
    a,f,who=a[good],f[good],who[good]
    people,ix=np.unique(who,return_inverse=True)
    parts=np.split(np.argsort(ix),np.cumsum(np.bincount(ix))[:-1])
    est=evaluate(a,f,method)
    boot=[]
    rng=np.random.default_rng(0)
    for i in range(2000):
        if i%25==0:check()
        j=np.concatenate([parts[k] for k in rng.integers(len(people),size=len(people))])
        boot.append(evaluate(a[j],f[j],method))
    assert np.isfinite([est,*boot]).all()
    return [len(a),len(people),est,*np.quantile(boot,[.025,.975]).tolist()]


def study203(w,name,dest,check):
    if name=='TP203-unmixed':
        return dict(rows=[['enVENT',False],['ISEAR',False]])
    f,who,y,l,x,_=second(w,check,False)
    _,data,_,_=rowdata(w,check)
    assert len(y)==7666 and np.isfinite(y).sum()==7488
    if name.startswith('TP203-cal'):
        return calibrate(data,f,who,y,check,dest,name.endswith('-deep'))
    cal=lane.read(w/'cards/TP203-cal/result.json')
    if not cal['opened']:
        return dict(closed='No rising sensitivity after both registered alternatives.',rows=[])
    method=cal['method'];rows=[]
    if name=='TP203-vector':
        for source,(ff,ww,yy,ll,xx,_) in [('ISEAR',(f,who,y,l,x,None)),('enVENT',first(w))]:
            own,far=distances(xx,ff,ww,'cosine').T
            rows.append([source,*table(np.column_stack((yy,far,own,ll)),ff,ww,method,check)])
    else:
        assert name in ('TP203-corner-second','TP203-halves-second')
        own,far=distances(encode(data),f,who,'euclidean').T
        for h in ([0,1] if 'halves' in name else [None]):
            use=half_mask(who,h)
            rows.append(['all' if h is None else str(h),*table(np.column_stack((y,far,own))[use],f[use],who[use],method,check)])
    return dict(rows=rows,method=method,matter=False)
