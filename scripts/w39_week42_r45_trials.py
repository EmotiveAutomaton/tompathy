"""TP205 calibration, held-writer predictions and the prespecified source comparison."""
import os
from pathlib import Path
import numpy as np
from scipy.stats import rankdata

import word_table_lane as lane


def roc_auc_score(sel,p):
    n=int(np.sum(sel))
    assert n and n<len(p)
    return (rankdata(p)[sel].sum()-n*(n+1)/2)/(n*(len(p)-n))


def point45(op,y,l,who,p,observed=False):
    r=op.run(y,{'plain':l[:,None],'own':p[:,None]},who,['plain'],
             [('own',[],['own'])],rot={},n_folds=5,B=2000 if observed else 8,
             n_shuffle=200 if observed else 0,seed=0)
    if r['void']:raise ValueError(r['reason'])
    return r['steps']['own']['mean_gain']


def corr45(y,l,p):
    a=rankdata(np.column_stack([y,p,l]),axis=0)
    a-=a.mean(0)
    a-=a[:,[2]]@(a[:,[2]].T@a)/(a[:,2]@a[:,2])
    return float(np.corrcoef(a[:,:2].T)[0,1])


def plant45(x,k,i):
    v=np.random.default_rng([45,k,i]).normal(size=x.shape[1])
    score=x@v
    return (score-score.mean())/score.std()


def third45(kind,truth,far,y,fold,ix,arm):
    if arm=='all':return np.flatnonzero(truth)
    if arm=='corner':return choose45(truth,far,[fold,0])
    if arm=='strong':return choose45(truth,y,[fold,1])
    return np.random.default_rng([45,kind,fold,ix]).choice(np.flatnonzero(truth),truth.sum()//3,replace=False)


def save45(path,**arrays):
    # Complete a single private file before exposing it to an engineering continuation.
    tmp=path.with_suffix('.tmp')
    with tmp.open('wb') as out:
        np.savez(out,**arrays)
        out.flush();os.fsync(out.fileno())
    os.replace(tmp,path)


def scores45(folder,k,x,f,y,who,check,rep,real=None):
    tag=FEEL45[k];positive=f==tag
    truth='measured' if real is not None else 'constructed'
    columns=3 if real is not None else rep
    path=folder/f'{tag}-{truth}'
    path.mkdir(parents=True,exist_ok=True)
    result=np.empty((len(y),columns))
    for i,test in enumerate(split45(who)):
        train=~test;m=positive[train];xx=x[train];held=x[test]
        for j in range(columns):
            check()
            file=path/f'fold-{i}-{j}.npz'
            if not file.exists():
                if real is None:
                    direction=plant45(x,k,j)
                    keep=choose45(m,direction[train],[45,k,i,j])
                else:
                    keep=third45(k,m,real[i],y[train],i,j,['all','corner','strong'][j])
                beta=fit45(xx,m,keep)
                save45(file,score=expit(held@beta[:-1]+beta[-1]),beta=beta)
            with np.load(file) as row:result[test,j]=row['score']
    assert np.isfinite(result).all()
    return result


def nulls45(folder,k,x,f,who,check):
    positive=f==FEEL45[k]
    path=folder/(FEEL45[k]+'-random')
    path.mkdir(parents=True,exist_ok=True)
    out=np.empty((len(f),100))
    for i,test in enumerate(split45(who)):
        train=~test;m=positive[train];xx=x[train];held=x[test]
        for j in range(100):
            check()
            file=path/f'fold-{i}-{j}.npz'
            if not file.exists():
                select=third45(k,m,None,None,i,j,'any')
                beta=fit45(xx,m,select)
                save45(file,score=expit(held@beta[:-1]+beta[-1]),beta=beta)
            with np.load(file) as row:out[test,j]=row['score']
    assert np.isfinite(out).all()
    return out


def compare45(op,y,l,who,sel,heads,random,check):
    def metric(p,full):
        g=point45(op,y[sel],l[sel],who[sel],p[sel],full)
        return [float(roc_auc_score(sel,p)),g['est'],corr45(y[sel],l[sel],p[sel])]
    null=[]
    for p in random.T:
        check();null.append(metric(p,False))
    refs=np.quantile(null,[0,.05,.5,.95,1],axis=0)
    stats=np.stack([metric(p,True) for p in heads.T])
    a,b,c=stats[1]
    return dict(rows=[[key,*z.tolist()] for key,z in zip(
        ['all','corner','strong','random min','random q05','random median','random q95','random max',
         'corner minus all','corner minus strong'],np.vstack((stats,refs,stats[1]-stats[0],stats[1]-stats[2])))],
         above=bool(b>refs[3,1]),positive=bool(c>0),named=bool(a>=refs[1,0]),
         inside=bool(refs[0,1]<=b<=refs[-1,1]))


def trials45(w,root,check,name,f,who,y,l,x,op):
    start=time.monotonic()
    build=root/'TP205-build.json'
    obj=lane.read(build)['result']
    assert obj['penalty']==PENALTY45 and obj['ratings']==20
    folder=root/'tp205-v1';folder.mkdir(exist_ok=True)
    if name.startswith('TP205-cal'):
        n=100 if name.endswith('-deep') else 20
        rows=[];totals=np.zeros(3,dtype=int)
        for k,tag in enumerate(FEEL45):
            sel=f==tag
            null=nulls45(folder,k,x,f,who,check)[sel]
            sims=scores45(folder,k,x,f,y,who,check,n)[sel]
            counts=np.zeros(3,dtype=int)
            for i in range(n):
                direction=plant45(x,k,i)[sel]
                d=(direction-direction.mean())/direction.std()
                e=np.random.default_rng([41,k,i]).normal(size=len(d))
                e=e-e.mean()-d*(d@e/len(e));e/=e.std()
                for j,link in enumerate([.1,.2,.3]):
                    check()
                    path=folder/f'trial-{k}-{i}-{j}.json'
                    if not path.exists():
                        target=d*link+np.sqrt(1-link**2)*e
                        assert abs(np.corrcoef(d,target)[0,1]-link)<1e-8
                        gains=[point45(op,target,l[sel],who[sel],p)['est'] for p in null.T]
                        val=point45(op,target,l[sel],who[sel],sims[:,i])['est']
                        lane.write(path,dict(gain=val,q95=float(np.quantile(gains,.95))))
                    z=lane.read(path);counts[j]+=int(z['gain']>z['q95'])
            rows.append([tag,n,*counts.tolist()])
            totals+=counts
        rising=bool(np.all(np.diff(totals)>=0) and totals[-1]>totals[0])
        rows.append(['pooled',5*n,*totals.tolist()])
        return dict(opened=rising,rows=rows,buildPin=lane.pin(build),seconds=time.monotonic()-start)
    cal=root/'TP205-cal.json'
    if not lane.read(cal)['result']['opened']:
        return dict(closed='No rising recovery',rows=[],seconds=time.monotonic()-start)
    k=FEEL45.index(name.split('-')[1]);far=[];digest=hashlib.sha256()
    for i,t,z in design45(w,f,who,y):
        far.append(z);digest.update(np.asarray(z,dtype='<f8').tobytes())
    assert digest.hexdigest()==obj['farPin']
    heads=scores45(folder,k,x,f,y,who,check,0,far)
    null=nulls45(folder,k,x,f,who,check)
    return dict(compare45(op,y,l,who,f==FEEL45[k],heads,null,check),calibration=lane.pin(cal),
                seconds=time.monotonic()-start)
