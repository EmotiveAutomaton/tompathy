"""TP202, contrast vs own. Calibration worlds are independent of measured forecasts."""
import numpy as np
from pathlib import Path
from scipy.stats import rankdata
import word_table_lane as lane
from w39_leg40 import write
from w39_week42_r44_strength import shapes,generated,operator,BLOCKS
from w39_week42_r44_ranking import rotations_for,KIND
from w39_week42_r45 import first,second,half_mask,KINDS,CHANNELS,weights

CELLS=['noise','common','typical','length',.10,.15,.20,.30,'own']
STEPS=[('contrast',[],['contrast']),('own',[],['own']),('rest_after_own',['own'],['rest'])]


def standard(a,axis=0):
    sd=a.std(axis,keepdims=True)
    if np.any(sd<=0):
        raise ValueError("Constant score")
    return (a-a.mean(axis,keepdims=True))/sd


def simulate(spec,cell,seed):
    y,base,_=generated(spec,'noise',seed)
    rng=np.random.default_rng(seed)
    z=standard(y)
    length=base['plain'][:,0]
    x=rng.normal(size=(len(z),10))
    if cell in ('common','length'):
        x+=.5*(z if cell=='common' else length)[:,None]
    elif cell=='typical':
        x[:,0]+=.8*rng.normal(size=len(z))
    elif cell=='own':
        x[:,0]=np.sqrt(.96)*x[:,0]+.2*z
    elif cell!='noise':
        # Unit contrast direction. Remove the sample projection before planting.
        a=standard(np.r_[1.,np.full(9,-1/9)])/np.sqrt(10)
        noise=x@a
        residual=standard(noise-z*(noise@z/len(y)))
        x+=np.outer(cell*z+np.sqrt(1-cell**2)*residual-noise,a)
    x=standard(x)
    rot=standard(rng.normal(size=(50,len(y))),1)
    return y,length,x,rot


def call(op,y,l,who,own,rest,rot):
    blocks={k:z[:,None] for k,z in [('plain',l),('contrast',own+rest),('own',own),('rest',rest)]}
    r=op.run(y,blocks,who,['plain'],STEPS,rot={'contrast':(rot+rest)[:,:,None]},n_folds=5,B=2000,n_shuffle=200,seed=0)
    if r['void']:raise ValueError(r['reason'])
    return r


def calibration(w,dest,check,op,deep):
    groups,pins=shapes(w,'second')
    trials={};null=[];count=100 if deep else 20
    for j,(k,(spec,who)) in enumerate(groups.items()):
        for i,cell in enumerate(CELLS):
            sample=[]
            for rep in range(count):
                check();seed=1000*j+100*i+rep
                file=dest/'worlds'/f'{seed}.json'
                if deep and rep<20:file=dest.parent/'TP202-cal'/'worlds'/file.name
                binding=dict(seed=seed,cell=cell,kind=k,op=BLOCKS,pins=pins,code=lane.pin(Path(__file__)))
                if file.exists():
                    saved=lane.read(file)
                    if saved['binding']!=binding:raise ValueError('Different calibration')
                    r=saved['result']
                else:
                    y,l,z,rot=simulate(spec,cell,seed)
                    r=call(op,y,l,who,z[:,0],-z[:,1:].mean(1),rot)
                    write(file,dict(binding=binding,result=r))
                sample.append(r)
            trials[k,str(cell)]=sample
            if i<4:null.append(float(np.quantile([r['steps']['contrast']['mean_gain']['est'] for r in sample],.95)))
            write(dest/'progress.json',dict(cells=len(trials),total=len(groups)*len(CELLS)))
    margin=max(null)
    if deep:margin=max(margin,lane.read(dest.parent/'TP202-cal/result.json')['margin'])
    rows=[];found={};rises={}
    for k in groups:
        hits=[]
        for cell in CELLS:
            sample=trials[k,str(cell)]
            v=[op.verdict(r,'adds',m=margin,step='contrast')['verdict'] for r in sample]
            gain=[r['steps']['contrast']['mean_gain']['est'] for r in sample]
            rows.append([k,str(cell),count,v.count('met'),v.count('void'),float(np.median(gain)),float(np.quantile(gain,.95))])
            if isinstance(cell,float):hits.append(v.count('met'))
        found[k]=next((c for c,h in zip(CELLS[4:8],hits) if h>=.8*count),None)
        rises[k]=hits==sorted(hits) and hits[-1]>hits[0]
    return dict(rows=rows,margin=margin,smallest=found,rises=rises,opened=all(rises.values()) and all(found.values()),operator=BLOCKS)


def partial(y,l,values,who,check):
    keys,ix=np.unique(who,return_inverse=True)
    data=np.column_stack([y,l,*values])
    def links(m):
        a=rankdata(m,axis=0)
        a-=a.mean(axis=0)
        a-=a[:,[1]]@(a[:,[1]].T@a)/(a[:,1]@a[:,1])
        return np.corrcoef(a[:,[0,2,3,4]].T)[0,1:]
    order=np.argsort(ix);parts=np.split(order,np.cumsum(np.bincount(ix))[:-1])
    rng=np.random.default_rng(0);draws=[]
    for i in range(2000):
        if i%100==0:check()
        sample=rng.integers(len(keys),size=len(keys))
        use=order[sample] if len(keys)==len(ix) else np.concatenate([parts[j] for j in sample])
        draws.append(links(data[use]))
    return np.column_stack([links(data),np.quantile(draws,[.025,.975],axis=0).T]).tolist()


def run45(w,name,dest,check):
    op,pin=operator(w,'workstation')
    if name.startswith('TP202-cal'):
        return calibration(w,dest,check,op,name.endswith('-deep'))
    cal=lane.read(w/'cards/TP202-cal/result.json')
    if not cal['opened']:
        return dict(closed='No rising, recovered calibration on both layouts.',rows=[])
    if name=='TP202-tally':
        halves=lane.read(w/'cards/TP202-halves-second/result.json')['rows']
        rows=[]
        for k in KINDS:
            r=lane.read(w/f'cards/TP202-{k}-second/result.json')['rows'][0]
            checks=[h['gain']['above_band'] and h['links'][0][0]>0 for h in halves if h['kind']==k]
            assert len(checks)==2
            rows.append([k,bool(r['decision']['verdict']=='met' and r['gain']['above_band'] and r['links'][0][0]>0 and all(checks)),r['gain']['hi']<cal['margin'],r['rest']['lo']>0,r['links'][2][0]])
        yes=sum(r[1] for r in rows);no=sum(r[2] for r in rows)
        return dict(rows=rows,word='met' if yes>=3 else 'lost' if no>=4 else 'could not say',margin=cal['margin'])
    f,who,y,l,x,ten=second(w,check,False)
    ww,bb=weights(w)
    z=standard(ten);rows=[]
    if name=='TP202-fitted':
        fa,_,ya,la,_,ta=first(w)
        active=np.ptp(ta,axis=0)>0
        za=standard(ta[:,active])
        for k in KINDS:
            check();fit=fa==k;use=(f==k)&np.isfinite(y)
            a=np.column_stack([standard(la[fit]),za[fit]])
            a-=a.mean(0)
            beta=np.linalg.solve(a.T@a+np.eye(a.shape[1]),a.T@standard(ya[fit]))[1:]
            score=z[use][:,active]@beta
            r=op.run(y[use],{'plain':l[use,None],'fitted':score[:,None]},who[use],['plain'],[('fitted',[],['fitted'])],n_folds=5,B=2000,n_shuffle=200,seed=0)
            rows.append([k,int(sum(use)),*map(float,[r['steps']['fitted']['mean_gain'][s] for s in ['est','lo','hi']])])
        return dict(rows=rows)
    halves=name=='TP202-halves-second'
    for k in KINDS if halves else [name.split('-')[1]]:
        j=CHANNELS.index(KIND[k]);use=(f==k)&np.isfinite(y)
        rest=-np.delete(z,j,axis=1).mean(1)
        # Fit the rotation's centre and spread on the full archive, without outcomes.
        rot=standard(rotations_for(x,ww,bb,[j],check)[j],1)
        for h in ([0,1] if halves else [None]):
            sel=use&half_mask(who,h);o=z[sel,j];other=rest[sel]
            r=call(op,y[sel],l[sel],who[sel],o,other,rot[:,sel])
            link=partial(y[sel],l[sel],[o+other,o,other],who[sel],check)
            rows.append(dict(kind=k,half=h,n=int(sum(sel)),gain=r['steps']['contrast']['mean_gain'],
                             own=r['steps']['own']['mean_gain'],rest=r['steps']['rest_after_own']['mean_gain'],
                             links=link,decision=op.verdict(r,'adds',m=cal['margin'],step='contrast')))
    return dict(rows=rows,operator=BLOCKS,qualification=pin,margin=cal['margin'])
