"""TP204. The within-feeling intercepts never enter scores for naming feelings."""
import numpy as np
from scipy.optimize import minimize
from scipy.special import log_softmax, softmax
from scipy.stats import rankdata
import word_table_lane as lane
from w39_leg40 import write
from w39_week42_r45 import first, second, operator, half_mask
from w39_week42_descriptions16 import saved_needs
from w39_week42_r44_pairs import projection

LABELS=['anger','fear','sadness','disgust','shame','guilt']
CELLS=['random','feeling',0.,.25,.5,1.]


def logistic(x,f,c,inside):
    assert np.array_equal(np.unique(c),np.arange(3))
    groups=(f[:,None]==np.arange(6)).astype(float) if inside else np.ones((len(f),1))
    a=np.column_stack([x,groups]);p=x.shape[1]
    y=np.eye(3)[c]
    def loss(v):
        b=v.reshape(-1,3)
        z=log_softmax(a@b,axis=1)
        g=a.T@(np.exp(z)-y);g[:p]+=b[:p]
        return float(-np.sum(z*y)+.5*np.sum(b[:p]**2)),g.ravel()
    fit=minimize(loss,np.zeros(3*a.shape[1]),jac=True,method='L-BFGS-B',
                 options=dict(ftol=1e-10,maxiter=1000))
    if not fit.success:raise ValueError(fit.message)
    b=fit.x.reshape(-1,3)
    return b[:p],b[p:]


def rotate(b,seed):
    # Haar frames on a 3-D subspace. All three norms and mutual angles are preserved.
    _,r=np.linalg.qr(b,mode='reduced')
    q,t=np.linalg.qr(np.random.default_rng(seed).normal(size=(200,*b.shape)),mode='reduced')
    q*=np.sign(np.diagonal(t,axis1=1,axis2=2))[:,None,:]
    a=q@r
    assert np.allclose(a.transpose(0,2,1)@a,b.T@b)
    return a


def load204(w,check):
    a,f,who,pin=projection(w)
    u,keys,y,_,x,_=second(w,check,False)
    tags,parent=saved_needs(w,check)
    assert np.array_equal(u,f) and np.array_equal(who,keys) and pin==parent['projectionPin']
    assert np.allclose(y,a['intensity'],equal_nan=True)
    k=np.array([LABELS.index(t) if t in LABELS else -1 for t in f])
    c=np.full(len(f),-1)
    for i,num in enumerate((1,2,5)):c[a['coping']==num]=i
    c[k<0]=-1
    assert sum(c>=0)==4330
    ok=(k>=0)&(k<3)&np.isfinite(y+a['pleasantness'])
    base=dict(need=tags,intensity=(y[:,None]==[2,3,4]).astype(float),
              pleasant=(a['pleasantness'][:,None]==1).astype(float))
    return x.astype(float),k,c,who,half_mask(who,1),ok,base


def logcheck(b,offset,x,f,c,train,test,rot):
    counts=np.zeros((6,3))
    np.add.at(counts,(f[train],c[train]),1)
    ref=np.log(counts/counts.sum(1,keepdims=True))
    i=f[test];j=c[test];idx=np.arange(len(i));xx=x[test]
    def value(w):
        z=log_softmax(xx@w+offset[i],axis=-1)
        return (z[...,idx,j]-ref[i,j]).mean(-1)
    gain=float(value(b))
    lo,hi=np.quantile(value(rot),[.025,.975])
    return [len(i),gain,float(lo),float(hi),bool(gain>hi)]


def evaluate204(op,parts,check,inside=True,gate=True,fit=True,seed=0):
    x,k,c,who,half,ok,base=parts
    output=[]
    for h in [0,1]:
        check()
        train=(half!=h)&(c>=0);test=(half==h)&(c>=0)
        b,offset=logistic(x[train],k[train],c[train],inside)
        rot=rotate(b,[204,seed,h])
        r={'half':h}
        if gate:r['gate']=logcheck(b,offset,x,k,c,train,test,rot)
        if fit:
            take=ok&(half==h)
            blocks={label:a[take] for label,a in base.items()}
            blocks['option']=x[take]@b
            a=op.run(np.eye(3)[k[take]],blocks,who[take],list(base),
                     [('option_after_need',[],['option'])],rot={'option':x[take]@rot},
                     n_folds=5,ridge=1.,B=500,n_shuffle=50,seed=0)
            if a['void']:raise ValueError(a['reason'])
            r['gain']=a['steps']['option_after_need']['mean_gain']
            r['verdict']=op.verdict(a,'adds',m=0.,step='option_after_need',group='all')['verdict']
            r['n']=int(take.sum())
        output.append(r)
    return output


def planted(parts,cell,rep):
    x,k,c,who,half,ok,base=parts
    rng=np.random.default_rng([204,rep])
    marked=c>=0
    cc=c.copy()
    if cell=='random':
        cc[marked]=rng.permutation(cc[marked])
    elif cell=='feeling':
        for g in range(6):
            sel=marked&(k==g);cc[sel]=rng.permutation(cc[sel])
    else:
        x=x.copy()
        v=rng.normal(size=x.shape[1]);v/=np.linalg.norm(v)
        s=x@v;sd=s[marked].std()
        for g in range(6):
            sel=k==g
            shift=(1-g if g<3 else 0)*cell*sd-s[sel].mean()
            x[sel]+=shift*v
        z=x[marked]@v/sd
        p=softmax(np.column_stack((-z,np.zeros(len(z)),z)),axis=1)
        cc[marked]=(p.cumsum(1)<rng.random((len(z),1))).sum(1)
    return x,k,cc,who,half,ok,base


def calibrate204(op,parts,dest,check,n):
    samples=[];null=[]
    for i,cell in enumerate(CELLS):
        group=[]
        for rep in range(n):
            check()
            base=dest.parent/'TP204-cal' if n==100 and rep<20 else dest
            file=base/'worlds'/f'{i}-{rep}.json'
            if not file.exists():
                made=planted(parts,cell,rep)
                result=evaluate204(op,made,check,seed=rep)
                hand=evaluate204(op,made,check,inside=False,gate=False,seed=rep) if i==1 else []
                write(file,dict(cell=cell,rep=rep,inside=result,handoff=hand))
            z=lane.read(file)
            assert z['cell']==cell and z['rep']==rep
            group.append(z)
            write(dest/'progress.json',dict(cell=i+1,trial=rep+1,of=n))
        if i<3:
            for h in (0,1):
                null.append(float(np.quantile([z['inside'][h]['gain']['est'] for z in group],.95)))
        samples.append(group)
    margin=max(null)
    if n==100:margin=max(margin,lane.read(dest.parent/'TP204-cal/result.json')['margin'])
    rows=[];hits=[]
    for i,group in enumerate(samples):
        yes=sum(all(r['verdict']=='met' and r['gain']['above_band'] and r['gain']['est']>=margin for r in z['inside']) for z in group)
        gate=sum(all(r['gate'][-1] for r in z['inside']) for z in group)
        beside=sum(all(r['gain']['above_band'] for r in z['handoff']) for z in group) if i==1 else None
        rows.append([str(CELLS[i]),n,gate,yes,beside])
        if i>=2:hits.append(yes)
    rises=hits==sorted(hits) and hits[-1]>hits[0]
    return dict(rows=rows,margin=margin,opened=rises,rises=rises,
                smallest=next((c for c,v in zip(CELLS[2:],hits) if v>=.8*n),None))


def outside204(w,parts,check):
    from w39_event import RATINGS
    x,k,c,*_=parts
    use=c>=0
    b,_=logistic(x[use],k[use],c[use],True)
    f,_,_,l,vec,_=first(w)
    with np.load(w/'copies/events.npz') as data:
        y=data['Y'][:,RATINGS.index('self_control')]
    z=vec@np.column_stack([b[:,2],rotate(b,204)[:,:,2].T])
    result=np.zeros(z.shape[1]);rows=[]
    for label in np.unique(f):
        check();sel=f==label
        a=rankdata(np.column_stack((l[sel],y[sel],z[sel])),axis=0)
        a-=a.mean(0)
        a-=a[:,[0]]@(a[:,[0]].T@a)/(a[:,0]@a[:,0])
        a=a[:,1:]/np.linalg.norm(a[:,1:],axis=0)
        links=a[:,0]@a[:,1:]
        result+=links*sel.sum()/len(f)
        rows.append([str(label),int(sel.sum()),float(links[0]),*np.quantile(links[1:],[.025,.975]).tolist()])
    rows.append(['weighted',len(y),float(result[0]),*np.quantile(result[1:],[.025,.975]).tolist()])
    assert np.isfinite(result).all()
    return dict(rows=rows,met=bool(result[0]>max(0.,rows[-1][-1])))


def study204(w,name,dest,check):
    op,_=operator(w,'workstation')
    data=load204(w,check)
    if name.startswith('TP204-cal'):
        return calibrate204(op,data,dest,check,100 if name.endswith('deep') else 20)
    cal=lane.read(w/'cards/TP204-cal/result.json')
    if not cal['opened']:return dict(closed='Calibration did not rise.',rows=[])
    if name=='TP204-gate':
        r=evaluate204(op,data,check,fit=False)
        return dict(rows=[[a['half'],*a['gate']] for a in r],opened=all(a['gate'][-1] for a in r))
    if not lane.read(w/'cards/TP204-gate/result.json')['opened']:
        return dict(closed='Open act could not be read from these texts.',rows=[])
    if name=='TP204-outside':return outside204(w,data,check)
    assert name in ('TP204-adds','TP204-handoff-form')
    r=evaluate204(op,data,check,inside=name=='TP204-adds',gate=False)
    return dict(rows=r,margin=cal['margin'],met=all(a['verdict']=='met' and a['gain']['above_band']
                and a['gain']['est']>=cal['margin'] for a in r))
