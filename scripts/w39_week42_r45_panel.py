"""First-panel descriptions. A constant competitor contributes zero at the fixed 1/9 weight."""
import numpy as np
from scipy.stats import rankdata


def lattice45(op,f,who,y,l,ten,check):
    from w39_cards import CHANNELS
    from w39_week42_r44_ranking import KIND
    if 'standard' in globals():
        scale=globals()['standard']
    else:
        from w39_week42_r45_calls import standard as scale
    active=np.ptp(ten,axis=0)>0
    z=np.zeros_like(ten,dtype=float)
    z[:,active]=scale(ten[:,active].astype(float))
    data=[]
    for k in np.unique(f):
        mask=(f==k)&np.isfinite(y)
        for j,ch in enumerate(CHANNELS):
            check()
            row=[str(k),ch,KIND.get(k)==ch,int(mask.sum())]
            if not active[j]:
                data.append(row+[None,None,None])
                continue
            contrast=z[:,j]-np.delete(z,j,axis=1).mean(1)
            r=op.run(y[mask],dict(plain=l[mask,None],contrast=contrast[mask,None]),
                     who[mask],['plain'],[('contrast',[],['contrast'])],n_folds=5,
                     rot={},B=500,n_shuffle=0,seed=0)
            if r['void']:raise ValueError(r['reason'])
            g=r['steps']['contrast']['mean_gain']
            data.append(row+[g[s] for s in ('est','lo','hi')])
    return data


def first45(name,check,op,pin,start,f,who,y,l,x,ww,ten,labels,bias):
    if name=='TP202-lattice-first':
        rows=lattice45(op,f,who,y,l,ten,check)
    else:
        assert name=='TP202-first' and list(labels)==[*CHANNELS[:8],CHANNELS[9]]
        z=standard(ten[:,np.ptp(ten,axis=0)>0].astype(float))
        rows=[]
        for k,ch in KIND.items():
            if ch not in labels:continue
            check()
            use=f==k
            j=labels.index(ch)
            own=z[use,j]
            rest=-np.delete(z[use],j,axis=1).sum(1)/9
            rot=standard(rotations_for(x,ww,bias,[j],check)[j],1)
            r=call(op,y[use],l[use],who[use],own,rest,rot[:,use])
            link=partial(y[use],l[use],[own+rest,own,rest],who[use],check)
            for (step,_,_),ci in zip(STEPS,link):
                g=r['steps'][step]['mean_gain']
                rows.append([k,ch,int(use.sum()),step,g['est'],g['lo'],g['hi'],g.get('above_band'),*ci])
    return dict(rows=rows,qualification=pin,constant='SHAME',seconds=time.monotonic()-start)
