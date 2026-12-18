"""December 18 bindings. Read answer columns only and keep private row keys local."""
import time
from collections import Counter,defaultdict
import numpy as np
from scipy.stats import rankdata
from scipy.special import expit
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_r44_panels import second,half_mask,CHANNELS
from w39_week42_r44_strength import first_panel,operator
from w39_week42_r44_ranking import KIND,PINS,verify_heads
from w39_week42_r44_bind import digest
from w39_week42_topup_bindings import isear_rows

EXTRA="COPING WHEN LONG ERGO TROPHO TEMPER EXPRES MOVE EXP1 EXP2 EXP10 PARAL CON PLAN FAIR MORL SELF RELA VERBAL NEUTRO".split()
KINDS=['anger','fear','sadness','disgust','shame']
PROJ='a740f187a5bec00a6b53ad96a22dab3186bbbc2e9a8a1674ba030f9d47b3bdd0'
FIX='The ISEAR codes are retrospective. No item wording or within-person causal direction is inferred.'


def rowdata(w,check):
    import pandas as pd
    path=w/'week42/intake/TP212-projection.tsv'
    require_pin(path,PROJ)
    header,*lines=path.read_text().splitlines()
    held=defaultdict(set)
    for line in lines:
        token,*values=line.split('\t')
        assert len(values)==len(EXTRA)
        held[token].add(tuple(values))
    root=w.parent/'person-teacher/cb'
    cols='SUBJ EMOT SIT PLEA EXPC INTS CAUS'.split()
    df=pd.read_csv(root/'isear.csv',usecols=cols,dtype=str,keep_default_na=False)[cols]
    clean=lambda x:x.strip().replace('\r\n','\n').replace('\r','\n')
    options=defaultdict(dict)
    for row in df.itertuples(index=False,name=None):
        key,*vals=map(clean,row)
        opts=held[digest('\x1f'.join([key,*vals]))]
        if not opts:raise ValueError("No original row")
        options[tuple(vals)][key]=opts
    bind=lane.read(w/'cards/TP175-bind/result.json')
    require_pin(root/'isear-meta.json',bind['sourcePin'])
    require_pin(root/'isear.json',lane.read(w/'cards/TP175-event/result.json')['pins']['reports'])
    rows=isear_rows(root/'isear-meta.json')
    candidates={}; saved=[]
    for row,txt in zip(rows,lane.read(root/'isear.json'),strict=True):
        key,person,feeling,*codes=row
        assert key==txt['id']
        opts=options[feeling,clean(txt['text']),*codes]
        candidates[person]=candidates.get(person,set(opts))&set(opts)
        saved.append((person,opts))
    table=[]
    for person,opts in saved:
        choices=set.union(*(opts[k] for k in candidates[person]))
        table.append([next(iter(z)) if len(z)==1 else '' for z in map(set,zip(*choices))])
    check()
    assert len(rows)==len(lines)==7666 and len(candidates)==1096
    data=dict(zip(EXTRA,map(np.asarray,zip(*table))))
    for i,k in [(2,'EMOT'),(3,'PLEA'),(4,'EXPC'),(5,'INTS'),(6,'CAUS')]:
        data[k]=np.array([row[i] for row in rows])
    return header.split('\t'),data,rows,lines


def first(w):
    ids,f,who,y,l=first_panel(w)
    carry=w/'copies/carry'
    for k,pin in PINS.items():
        if k.startswith('copies/'):require_pin(w/k,pin)
    q=w.parents[1]/lane.read(w.parent/'week-20261122/Q21-transfer.json')['mirror']
    require_pin(q/'envent-ten.npz',PINS['../week-20261122/jobs/Q21/envent-ten.npz'])
    assert np.array_equal(ids,np.load(carry/'envent-ids.npy',allow_pickle=False))
    with np.load(carry/'envent-mark.npz') as a,np.load(q/'envent-ten.npz') as b:
        x=a['x'];ten=b['ten']
        verify_heads(x,a['channels'],a['scores'],ten,[*CHANNELS[:8],CHANNELS[9]])
    return f,who,y,l,x,ten


def corr_ci(y,x,who,group,check,control=None):
    # Residualize inside feeling, bootstrap whole people on the fixed residuals.
    keys,ix=np.unique(who,return_inverse=True)
    mat=np.column_stack((y,x)).astype(float)
    for k in np.unique(group):
        use=group==k
        design=np.ones((sum(use),1))
        if control is not None:design=np.column_stack((design,control[use]))
        mat[use]-=design@np.linalg.lstsq(design,mat[use],rcond=None)[0]
    u,v=mat.T
    sums=np.column_stack([np.bincount(ix,weights=z) for z in (np.ones(len(y)),u,v,u*v,u*u,v*v)])
    def calc(z):
        n,a,b,ab,aa,bb=z.T
        return (ab-a*b/n)/np.sqrt((aa-a*a/n)*(bb-b*b/n))
    rng=np.random.default_rng(0);draws=[]
    for _ in range(20):
        check()
        draws.extend(calc(sums[rng.integers(len(keys),size=(100,len(keys)))].sum(1)))
    return [float(calc(sums.sum(0))),*np.quantile(draws,[.025,.975]).tolist()]


def ints(w,check):
    _,data,_,_=rowdata(w,check)
    a,p,b,l,vec,_=first(w)
    f,who,y,length,x,_=second(w,check,False)
    gauge={}
    for k in KINDS:
        use=a==k
        gauge[k]=corr_ci(b[use],l[use],p[use],a[use],check)
    def sign(z):
        return int(z[1]>0)-int(z[2]<0)
    gs=[sign(z) for z in gauge.values()]
    gaugeSign=next((j for j in [-1,1] if gs.count(j)>=4),0)
    # Only explicit vegetative fields. Count positive ticks, never infer absent codes from -1.
    signs=np.array([np.where(data[k]=='','-1',data[k]).astype(int) for k in ['ERGO','TROPHO','TEMPER']]).T
    body=np.where((signs>=0).all(1),signs.sum(1),np.nan)
    z=vec.astype(float)-vec.mean(0)
    pred=(x-vec.mean(0))@np.linalg.solve(z.T@z+np.eye(z.shape[1]),z.T@(b-b.mean()))+b.mean()
    curves=[];est={}
    for label,score in [('body',body),('logWords',length),('head',pred)]:
        est[label]=[]
        for h in [0,1]:
            ok=half_mask(who,h)&np.isfinite(y+score)
            est[label].append(corr_ci(y[ok],score[ok],who[ok],f[ok],check,length[ok] if label=='head' else None))
        for k in sorted(set(f)):
            ok=(f==k)&np.isfinite(y+score)
            values=score.copy()
            if label=='head':
                values[ok]-=(length[ok]-length[ok].mean())*np.polyfit(length[ok],score[ok],1)[0]
            curves.append([label,k,*[float(values[ok&(y==i)].mean()) for i in range(1,5)]])
    votes={}
    for k,vals in est.items():
        s,t=map(sign,vals)
        votes[k]=(s if s==t else 0)*(gaugeSign if k=='logWords' else 1)
    agreed=next((i for i in [1,-1] if list(votes.values()).count(i)>=2 and -i not in votes.values()),0)
    provisional=votes['head'] if not votes['body'] and not votes['logWords'] else 0
    return dict(gauge=gauge,estimates=est,curves=curves,votes=votes,gaugeSign=gaugeSign,
                direction=agreed or provisional,provisional=bool(provisional),excludedSigns=int(np.isnan(body).sum()))


def study(w,name,dest,check):
    from w39_week42_r45_sensitivity import CHECKS, sensitivity
    if name in CHECKS:
        return sensitivity(w, name, check)
    from w39_week42_r45_followup import PARENTS, followup
    if name in PARENTS:
        return followup(w, name, check)
    start=time.monotonic()
    if name=='TP212-fields':
        header,data,rows,lines=rowdata(w,check)
        # Census uses original counts, before ambiguous matches are omitted from paired analyses.
        counts={k:dict(Counter(v.tolist())) for k,v in data.items()}
        for k,values in zip(EXTRA,zip(*(line.split('\t')[1:] for line in lines))):
            counts[k]=dict(Counter(values))
        result=dict(header=header,counts=counts,unresolved={k:int(sum(v=='')) for k,v in data.items()},
                    projection=PROJ,people=1096,reports=7666)
    elif name=='TP212-ints':
        result=ints(w,check)
    elif name=='TP212-readings':
        from w39_week42_topup_isear import BASE_INTAKE
        a=first(w); b=second(w,check,False)
        proof=lane.read(w/'cards/TP175-event/result.json')['pins']
        assert proof['encoder']==BASE_INTAKE
        ww,bb=weights(w)
        assert np.allclose(expit(b[4].astype(float)@ww.T+bb),b[5][:,:9],atol=1e-5,rtol=0)
        result=dict(encoder=BASE_INTAKE,channels=CHANNELS,first=np.ptp(a[5],axis=0).tolist(),
                    second=np.ptp(b[5],axis=0).tolist(),dimensions=[list(s[4].shape) for s in (a,b)])
    elif name=='TP212-rescore':
        op,_=operator(w,'workstation')
        direction=lane.read(w/'cards/TP212-ints/result.json')['direction']
        margin=lane.read(w/'cards/TP188-cal-second/result.json')['margin']
        rows=[]
        f,who,y,l,x,ten=second(w,check,False)
        for k in KINDS+['halves']:
            key='TP188-'+k+'-second'
            for p in lane.read(w/'cards'/key/'result.json')['panels']:
                r=p['result'];kind=p['feeling'];use=(f==kind)&half_mask(who,p['half'])&np.isfinite(y)
                assert sum(use)==p['events']
                if r['void']:
                    rows.append([key,kind,p['half'],None,None,'void']);continue
                j=CHANNELS.index(KIND[kind])
                u=rankdata(y[use]);v=rankdata(ten[use,j]);z=rankdata(l[use])
                co=float(np.corrcoef(u-np.polyval(np.polyfit(z,u,1),z),v-np.polyval(np.polyfit(z,v,1),z))[0,1])
                g=dict(mean_gain=r['own'],shuffles=r['shuffles'])
                verdict=op.verdict(dict(steps=dict(own=dict(groups=dict(all=g))),counts=r['counts']),'adds',m=margin,step='own')
                rows.append([key,kind,p['half'],co,r['own']['est'],verdict['verdict'] if direction and p['half'] is None else 'description'])
        result=dict(direction=direction,rows=rows,margin=margin)
    elif name=='TP207-bind':
        from w39_week42_negotiation16 import project
        bound=lane.read(w/'cards/TP198-bind/result.json')
        src=w.parent/'readers/data/casino/data/casino.json'
        require_pin(src,bound['sourcePin'])
        rows,labels=project(src.read_text('utf8'))
        marked={r[0] for r,z in zip(rows,labels) if z}
        assert len(marked)==396 and len(rows)==11919
        root=w/'leg40/inputs/Q62-source'
        require_pin(root/'done.json',lane.read(w/'cards/TP197-bind/result.json')['tables']['Q62'])
        dims=Counter()
        for file,pin in sorted(lane.read(root/'done.json')['batches'].items()):
            check();require_pin(root/file,pin)
            with np.load(root/file) as a:
                assert len(a['x'])==len(a['needX']) and np.isfinite(a['x']).all()
                dims[str(a['x'].shape[1])]+=len(a['x'])
        cal=lane.read(w/'cards/TP198-cal/result.json')['labels']['small-talk']
        cells=cal['cells'];curve=[r['recovered'] for r in cells if r['typed'] and r['beta']==0]
        result=dict(turns=len(rows),unlabelled=sum(r[0] not in marked for r in rows),dims=dict(dims),
                    cells=cells,rises=bool(curve==sorted(curve) and curve[-1]>curve[0]))
    elif name.startswith('TP205-'):
        from w39_week42_r45_transfer import study205
        result=study205(w,name,dest,check)
    elif name=='TP207-confirm':
        from w39_week42_r45_reader import confirm45
        result=confirm45(w,check)
    elif name=='TP202-lattice-second':
        from w39_week42_r45_panel import lattice45
        f,who,y,l,_,ten=second(w,check,False)
        result=dict(rows=lattice45(operator(w,'workstation')[0],f,who,y,l,ten,check))
    elif name.startswith('TP204-'):
        from w39_week42_r45_option import study204
        result=study204(w,name,dest,check)
    elif name.startswith('TP203-'):
        from w39_week42_r45_corner import study203
        result=study203(w,name,dest,check)
    else:
        from w39_week42_r45_contrast import run45
        result=run45(w,name,dest,check)
    return dict(result,seconds=time.monotonic()-start)


def weights(w):
    model=w.parent/'week-20261122/TP58-candidate-b/payload/models/channels.npz'
    require_pin(model,lane.read(w/'cards/TP188-build/result.json')['channelHead'])
    with np.load(model) as data:
        params=data['parameters']
    return params[:-1].T,params[-1]
