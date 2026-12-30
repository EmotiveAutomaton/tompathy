"""Round 48 paired tests using frozen rows. Fits use only training components."""
import numpy as np
import word_table_lane as lane
from r46_features import batchwrite
from r48_lock import seed
from scipy.special import expit

ARMS=["Glass38","dense384","orthogonal","stanceCosine","semanticGate"]


def complement(x,z,tr):
    a=x[tr].reshape(-1,384)
    b=z[tr].reshape(-1,38)
    mu=a.mean(0)
    cross=(a-mu).T@(b-b.mean(0))/len(a)
    q=np.linalg.qr(cross,mode="complete")[0][:,38:]
    err=float(np.max(abs(q.T@cross)))
    assert err < 1e-10 and q.shape==(384,346)
    return (x-mu)@q,err


def views(x,z,tr):
    h,error=complement(x,z,tr)
    dot=np.einsum("ij,ij->i",x[:,0],x[:,1])
    gate=expit((dot-dot[tr].mean())/max(dot[tr].std(),1e-7))
    return [z,x,np.concatenate([z,h],2),
            np.concatenate([z,np.stack([dot,1-dot],1)[:,:,None]],2),
            z*gate[:,None,None]],error


def paired_boot(a,group,tag,check):
    names,index=np.unique(group,return_inverse=True)
    tab=np.zeros((len(names),1+a.shape[1]))
    np.add.at(tab,index,np.column_stack([np.ones(len(a)),a]))
    rng=np.random.default_rng(seed(tag))
    samples=[]
    for i in range(20):
        check()
        w=rng.multinomial(len(names),np.ones(len(names))/len(names),size=100)
        s=w@tab
        samples.append((s[:,1:]-s[:,[1]])/s[:,[0]])
    lo,hi=np.quantile(np.vstack(samples),[.025,.975],axis=0)
    return dict(groups=len(names),n=len(a),arms=ARMS,means=a.mean(0).tolist(),
                gain=(a-a[:,[0]]).mean(0).tolist(),lo=lo.tolist(),hi=hi.tolist())


def survey(root,plan,check):
    from r47_survey import PANEL, assignment, bank, centered, credits, roster, staged, q
    old=root.parents[1]/"r47/dec28a"
    f=old/"dec28a-b09/components/TP279-blind.json"
    assert lane.pin(f)=="f76a606eded3bb66913947c2f38c2320979d93785c97d2e63a66bccdb17c14aa"
    base=lane.read(f)["result"]
    rows,panels=roster(staged("B1",plan["open"]["B1"]),check)
    assert q.digest([q.digest(r) for r in rows])==base["inputs"]["roster"]
    folder=old/"glass"/PANEL
    bank(folder,base["metadata"])
    with np.load(folder/"inputs.npz",allow_pickle=False) as z:
        ix=z["indices"]
        x=z["base"][ix].astype(float)
        h=z["glass"][ix].astype(float)
    assert x.shape==(71421,2,384) and h.shape==(71421,2,38)
    groups=[]
    rates=[]
    files=[]
    errors=[]
    for j,(title,sec,g,n) in enumerate(panels):
        parent=old/"dec28a-b09"/f"survey-{j}.npz"
        assert lane.pin(parent)==base["panels"][title]["forecast"]
        with np.load(parent,allow_pickle=False) as p:
            assert np.array_equal(p["groups"],g) and np.array_equal(p["sizes"],n)
            assert np.array_equal(p["folds"],assignment(g,title))
            y=p["keys"]
            folds=np.repeat(p["folds"],n)
            pred=np.full((len(y),5),np.nan)
            pred[:,:2]=p["scores"][:,:2]
            prior=p["credits"][:,:2]
        first=np.cumsum(n)-n
        target=centered(y,first,n)
        w=1/np.repeat(n,n)
        for k in range(5):
            tr=folds!=k
            a,err=views(x[sec],h[sec],tr)
            errors.append(err)
            for u in range(2,5):
                check()
                v=a[u]
                ctx=v[:,0]
                ctx=(ctx-ctx[tr].mean(0))/np.maximum(ctx[tr].std(0),1e-6)
                val=centered(v[:,1],first,n)
                feature=np.column_stack([val,ctx*val])
                sd=feature[tr].std(0)
                feature/=np.where(sd>1e-6,sd,1.)
                z=feature[tr]
                zw=z.T*w[tr]
                beta=np.linalg.solve(zw@z+100*np.eye(z.shape[1]),zw@target[tr])
                pred[~tr,u]=feature[~tr]@beta
        vals=credits(pred,y,n)
        assert np.array_equal(vals[:,:2],prior)
        path=root/plan["block"]/f"survey48-{j}.npz"
        batchwrite(path,pred=pred,truth=y,sizes=n,groups=g,folds=folds,credits=vals)
        files.append(lane.pin(path))
        rates.append(vals)
        groups.extend(title+":"+v for v in g)
    info=paired_boot(np.vstack(rates),groups,"survey48",check)
    assert info["groups"]==132 and info["n"]==30051
    assert np.allclose(info["means"][:2],base["panels"]["all"]["accuracy"][:2])
    return dict(info,files=files,parent=lane.pin(f),maxError=max(errors),
                gapClosed=info["gain"][2]/info["gain"][1],entailmentModel=False)


def wiki(root,check):
    from r47_rooms import cache
    from r46_text import wiki as source
    old=root.parents[1]/"r46/dec26a"
    rows,labels,groups,(fold,mask)=source(old,check)
    z,_,pin=cache(old,"wiki",rows)
    with np.load(old/"glass/wiki/inputs.npz",allow_pickle=False) as a:
        x=a["base"][a["indices"]].astype(float)
    y=labels["attack"]
    assert x.shape==(3428,2,384) and len(y)==1714 and sum(mask)==445
    logits=np.full((len(y),5),np.nan)
    steps=[]
    errors=[]
    for k in range(5):
        train=fold!=k
        arms,err=views(x,z,np.repeat(train,2))
        errors.append(err)
        step=[]
        for j,arm in enumerate(arms):
            check()
            v=arm.reshape(len(x),-1)
            v=v[::2]-v[1::2]
            sd=v[train].std(0).clip(1e-6)
            v=v/sd
            a=v[train]
            beta=np.linalg.solve(a.T@a+100*np.eye(a.shape[1]),a.T@(2*y[train]-1))
            logits[~train,j]=2*(v[~train]@beta)
            if j in (0,2):
                # Response-side RAGE is Glass coordinate 5 in both designs.
                step.append(float(2*beta[arm.shape[2]+5]))
        steps.append(step)
    assert np.isfinite(logits).all()
    value=y[:,None]*logits-np.logaddexp(0,logits)
    path=root/"wiki48.npz"
    assert not path.exists()
    batchwrite(path,logits=logits,labels=y,groups=groups,folds=fold,mask=mask,steps=steps)
    return dict(all=paired_boot(value,groups,"wiki48",check),
                isolated=paired_boot(value[mask],groups[mask],"wiki48-isolated",check),
                step=steps,signAgreement=int(sum(np.sign(a)==np.sign(b) for a,b in steps)),
                maxError=max(errors), source=pin, forecast=lane.pin(path))
