"""TP205 on W. Refit locally on the same full training roster, never on the transfer source."""
import numpy as np
from scipy.special import expit
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40 import write
from w39_week42_r45 import first, second, operator
from w39_week42_r45_heads import FEEL45, choose45, design45, fit45, PENALTY45
from w39_week42_r45_trials import point45, corr45, roc_auc_score, third45

PINS45 = {'TP205-anger-first': '527e5e2a0cdea0c33051a575795271049d687d48ab9bf7672bd1df0f41fe8f3e', 'TP205-build': '06c2a5c03a8af8330cf3ef3cbb754d9b1c8e7425516cfd199c1685807cbf7cd7', 'TP205-cal': 'ec6c7435c2c17615db8899cf6d0e9d023f34d6e5a173efafab9dcb493d9f3ecb', 'TP205-disgust-first': '01c78e281aa58c0eab8b0fc0ea1c74c206491df3072c0c2cf0897fbfc55d043f', 'TP205-fear-first': '7f49b238c90be12bea78bcab89e85d5a69e3e26bb106e77de81133bc8dda7409', 'TP205-sadness-first': '0cb67b22bcc3b58a262f74cad12d7d3a45d739ba374724ba36bf552e1399983a', 'TP205-shame-first': 'b261cacf68278041db5de72720cc3b250fbe65cc362410f67f658df9ca148b1a'}


def reference(w,name):
    path=w.parents[1]/'docs/exchange/r42/block-123/results'/(name+'.json')
    require_pin(path,PINS45[name])
    return lane.read(path)['aggregate']


def decisions(w,results):
    rows=[]
    for k in FEEL45:
        a=reference(w,'TP205-'+k+'-first')
        b=results[k]
        passed=a['above'] and a['positive'] and a['named'] and b['above'] and b['positive']
        rows.append([k,a['above'],a['positive'],a['named'],b['above'],b['positive'],passed,a['inside'] and b['inside']])
    yes=sum(z[-2] for z in rows);null=sum(z[-1] for z in rows)
    return dict(rows=rows,word='met' if yes>=3 else 'null' if null>=4 else 'could not say')


def study205(w,name,dest,check):
    assert reference(w,'TP205-build')['penalty']==PENALTY45
    assert reference(w,'TP205-cal')['opened']
    if name=='TP205-tally':
        return decisions(w,lane.read(w/'cards/TP205-second/result.json')['results'])
    assert name=='TP205-second'
    op,_=operator(w,'workstation')
    f,people,y,_,x,_=first(w)
    ff,ww,yy,ll,xx,_=second(w,check,False)
    assert x.shape==(6600,384) and xx.shape==(7666,384)
    x=x.astype(float);xx=xx.astype(float)
    fold,test,far=list(design45(w,f,people,y))[-1]
    assert fold==5 and not test.any()
    summary={};all_rows=[]
    for index,k in enumerate(FEEL45):
        truth=f==k;target=ff==k;use=target&np.isfinite(yy)
        chunk=[]
        for j in range(103):
            check()
            path=dest/'heads'/f'{k}-{j}.npz'
            if not path.exists():
                if j==0:sel=np.flatnonzero(truth)
                elif j==1:sel=choose45(truth,far,[fold,0])
                elif j==2:sel=choose45(truth,y,[fold,1])
                else:sel=third45(index,truth,None,None,fold,j-3,'any')
                beta=fit45(x,truth,sel)
                path.parent.mkdir(parents=True,exist_ok=True)
                tmp=path.with_suffix('.part')
                with tmp.open('wb') as file:np.savez(file,beta=beta,score=expit(xx@beta[:-1]+beta[-1]))
                tmp.replace(path)
            with np.load(path) as saved:
                score=saved['score']
                assert score.shape==(len(ff),) and np.isfinite(score).all()
            gain=point45(op,yy[use],ll[use],ww[use],score[use],j<3)
            chunk.append([float(roc_auc_score(target,score)),gain['est'],corr45(yy[use],ll[use],score[use])])
        vals=np.asarray(chunk)
        refs=np.quantile(vals[3:],[0,.05,.5,.95,1],axis=0)
        _,b,c=chunk[1]
        summary[k]=dict(above=bool(b>refs[3,1]),positive=bool(c>0),inside=bool(refs[0,1]<=b<=refs[-1,1]))
        keys=['all','corner','strong','random min','random q05','random median','random q95','random max',
              'corner minus all','corner minus strong']
        for key,z in zip(keys,np.vstack((vals[:3],refs,vals[1]-vals[0],vals[1]-vals[2])),strict=True):
            all_rows.append([k,key,int(use.sum()),*z.tolist()])
        write(dest/'progress.json',dict(kinds=len(summary),total=5))
    return dict(results=summary,rows=all_rows)
