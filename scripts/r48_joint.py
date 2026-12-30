"""Train-only, multi-coordinate intervention checks across the frozen W panel."""
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r46_atlas import differences, reference
from r46_features import batchwrite
from r47_transport import lift, perp
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import linear_sum_assignment


def simplex(x):
    """Euclidean projection of rows onto the probability simplex."""
    v=np.sort(x,axis=1)[:,::-1]
    u=(v.cumsum(1)-1)/np.arange(1,v.shape[1]+1)
    k=np.maximum(0,(v>u).sum(1)-1)
    return np.maximum(x-u[np.arange(len(x)),k,None],0)


def aa(points, k=8):
    # Alternating projected least squares in the training-set convex hull.
    centres=[]
    distance=np.sum(points**2,axis=1)
    for _ in range(k):
        j=int(distance.argmax())
        centres.append(j)
        distance=np.minimum(distance,np.sum((points-points[j])**2,axis=1))
    weights=np.zeros((k,len(points)))
    weights[np.arange(k),centres]=1.
    coeff=np.full((len(points),k),1/k)
    norm=float(np.linalg.norm(points,2)**2)
    for _ in range(40):
        v=weights@points
        step=1/max(np.linalg.norm(v,2)**2,1e-10)
        for _ in range(4):
            coeff=simplex(coeff-step*((coeff@v-points)@v.T))
        grad=coeff.T@(coeff@v-points)@points.T
        weights=simplex(weights-grad/max(norm*np.linalg.norm(coeff,2)**2,1e-10))
    return weights@points


def volume(points,start):
    """Inverse-simplex log-volume objective and a soft negative-coordinate penalty."""
    z=np.column_stack([points,np.ones(len(points))])
    k=z.shape[1]
    b=np.linalg.inv(np.column_stack([start,np.ones(k)]))
    # Only update in the tangent space preserving affine sum-to-one.
    def objective(q):
        return -np.linalg.slogdet(q)[1]+.08*np.maximum(-z@q,0).sum()
    for _ in range(80):
        value=objective(b)
        grad=-np.linalg.inv(b).T-.08*z.T@(z@b<0)
        grad-=grad.mean(1,keepdims=True)
        step=.05/max(1.,np.linalg.norm(grad))
        for j in range(30):
            proposal=b-step*grad
            if objective(proposal)<value:
                b=proposal
                break
            step*=.5
        else:
            break
    vertices=np.linalg.inv(b)
    assert np.allclose(vertices[:,-1],1,atol=1e-6)
    return vertices[:,:-1]


def directions(x):
    # Use seven principal dimensions for eight affine vertices, no whitening.
    _,axes=np.linalg.eigh(x.T@x)
    axes=axes[:,-7:]
    z=x@axes
    a=aa(z)
    b=volume(z,a)
    def norm(m):
        return m/np.linalg.norm(m,axis=1,keepdims=True).clip(1e-10)
    u=norm(a@axes.T)
    v=norm(b@axes.T)
    _,perm=linear_sum_assignment(-u@v.T)
    joint=norm(u+v[perm])
    return np.vstack([np.eye(38)[5],joint])


def effect(h, g, y, dirs):
    # Compute the hybrid response by partialling out the fitted perpendicular
    # stream. All parameters come from training rows for the current fold.
    h=h-h.mean(0)
    h/=np.sqrt(np.mean(h**2)).clip(1e-12)
    y=y-y.mean()
    mat=h.T@h
    coef=cho_solve(cho_factor(mat+12*np.eye(mat.shape[0])),h.T@g)
    basis,move,_=lift(coef)
    changes=dirs@move.T
    achieved=changes@coef
    ok=np.linalg.norm(achieved-dirs,axis=1)<1e-8
    drift=float(abs(perp(changes,basis)).max())
    assert drift<1e-12
    residual=perp(h,basis)
    design=np.column_stack([g,residual])
    m=design.T@design
    coef2=cho_solve(cho_factor(m+12*np.eye(len(m))),design.T@y)
    ref=cho_solve(cho_factor(g.T@g+12*np.eye(g.shape[1])),g.T@y)
    # Report attainable projection magnitudes even for a non-identifiable direction.
    return dirs@ref, achieved@coef2[:38],ok,drift


def run(root,check):
    import r45_wiki_probe as probe

    old=root.parents[1]/"r46/dec26a"
    bind=lane.read(root/"results/TP285-bind.json")["result"]
    assert bind["d4"] is False and set(bind["receipts"]) >= {"TP276-deep","TP278-deep"}
    ids,g,fold=reference(old)["main"]
    g=g[:,:38]
    with np.load(old/"glass/wiki/attack-main.npz",allow_pickle=False) as f:
        assert np.array_equal(f["groups"],ids)
        y=f["y"].astype(float)
    folder=root/"joint-sign"
    folder.mkdir(exist_ok=True)
    specs=[]
    for j in range(5):
        check()
        tr=fold!=j
        a=g[tr]
        a=(a-a.mean(0))/a.std(0).clip(1e-10)
        specs.append((tr,a,directions(a)))
    order=None
    count=0
    results={}
    for tag in probe.TAGS:
        check()
        x,keys,source=probe.states(root.parents[1]/"r45/dec23a",tag,check)
        if order is None:
            order=keys
        assert order==keys
        hits=np.zeros((2,2),int)
        final=np.zeros_like(hits)
        maxDrift=0.
        files=[]
        for layer in range(x.shape[2]):
            check()
            path=folder/f"{tag}-{layer:03d}.npz"
            if not path.exists():
                h=differences(x[:,:,layer,:])[ids]
                stats=[]
                for tr,a,dirs in specs:
                    check()
                    stats.append(effect(h[tr],a,y[tr],dirs))
                ref,hybrid,valid,drift=map(np.array,zip(*stats,strict=True))
                batchwrite(path,ref=ref,hybrid=hybrid,valid=valid,drift=drift,
                           source=source,directions=np.stack([d for _,_,d in specs]))
            with np.load(path,allow_pickle=False) as saved:
                assert saved['source'].item()==source
                valid=saved["valid"]&(np.abs(saved["ref"])>1e-10)
                agree=(saved["ref"]*saved["hybrid"]>0)&valid
                maxDrift=max(maxDrift,float(saved["drift"].max()))
            take=np.array([[agree[:,i].sum(),valid[:,i].sum()] for i in (slice(0,1),slice(1,None))])
            hits+=take
            final=take
            files.append(lane.pin(path))
            count+=1
            lane.write(Path(__file__).parents[1]/"progress.json",dict(tag=tag,depth=layer,completed=count,total=146))
        del x
        results[tag]=dict(layers=len(files),all=hits.tolist(),last=final.tolist(),
                          maxDrift=maxDrift,pins=files)
    assert count==146 and len(results)==7
    return dict(encoders=results,layers=count,primary=False,rawText=False)
