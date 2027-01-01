"""Stage 0 design checks using synthetic standardized response residuals only.

Simulate one outcome per scored row, with one latent score and shared shock
per independent cluster. Use cluster means with equal cluster weight. This
allows exact sampling of the Gaussian row-noise mean without expanding a
large cluster into copies. The engine never reads the human outcomes here.
"""
import hashlib
from pathlib import Path

import numpy as np
from scipy.stats import t
from r50_lock import seed
import word_table_lane as lane

B={"winning":(6369,1418),"annomi":(4651,133),"prism":(1269,1269)}
W={"awry-wiki":(1714,1714),"awry-cmv":(2568,2568),"casino":(1680,840),
   "casino-deal":(389,389),"multipico":(94342,506),"habermas":(446,446)}


def predictions(x,y,fold):
    yhat=np.empty_like(y)
    for f in np.unique(fold):
        test=fold==f
        train=x[~test]
        yhat[test]=x[test]@np.linalg.solve(train.T@train+np.eye(x.shape[1]),train.T@y[~test])
    return yhat


def experiment(label,rows,n,i,counts=None):
    rng=np.random.default_rng(seed(f"layout:{label}:{i}"))
    if counts:
        assert n==rows==sum(counts) and len(counts)==4
        fold=np.repeat(np.arange(4),counts)
    else:
        fold=rng.permutation(n)%5
    sizes=np.full(n,rows//n)
    sizes[:rows%n]+=1
    x=rng.normal(size=(n,9))
    base=np.column_stack((np.ones(n),x[:,:4]))
    echo=.55*x[:,2]+.83*x[:,4]
    user=np.column_stack((base,echo))
    lexical=np.column_stack((user,x[:,7:9]))
    # This term can be correlated with the easy controls even under confounding.
    partner=.5*x[:,2]-.35*echo+x[:,5]
    floor=x[:,6]*partner
    joint=np.column_stack((user,partner,floor))
    noise=.72*rng.normal(size=n)+.70*rng.normal(size=n)/np.sqrt(sizes)
    halo=noise+base@np.array([0.,.2,-.15,.2,.3])+.52*echo
    signal=-.54*floor if label.startswith("casino") else .43*partner-.36*floor
    planted=halo+signal
    shuffled=planted.copy()
    for j in np.unique(fold):
        ix=fold==j
        shuffled[ix]=rng.permutation(planted[ix])
    y=np.column_stack((shuffled,halo,planted))
    def loss(design):
        return .5*(predictions(design,y,fold)-y)**2
    ref=loss(joint)
    difference=np.stack([loss(m)-ref for m in (base,user,lexical)])
    gain=difference.mean(1)
    if counts:
        # Conditional on the four observed strata. No four-group asymptotics.
        var=sum((fold==f).sum()*difference[:,fold==f].var(1,ddof=1)
                for f in range(4))/(n*n)
    else:
        var=difference.var(1,ddof=1)/n
    lower=gain-t.ppf(.975,n-1)*np.sqrt(var)
    return dict(calls=(lower[:2]>0).all(0).astype(int).tolist(),gain=gain.tolist())


def run(root,unit,check,designs,counts):
    pin=lane.pin(Path(__file__))
    folder=root/"controls"/unit
    folder.mkdir(parents=True,exist_ok=True)
    results={}
    for label,(rows,n) in designs.items():
        chain=hashlib.sha256()
        runs=[]
        for batch in range(20):
            check()
            p=folder/f"{label}-{batch}.json"
            if not p.exists():
                bank=[experiment(label,rows,n,i,counts.get(label)) for i in range(batch*10,batch*10+10)]
                lane.write(p,dict(operator=pin,batch=batch,label=label,bank=bank))
            bank=lane.read(p)
            assert bank["operator"]==pin and bank["label"]==label and bank["batch"]==batch
            runs+=bank["bank"]
            chain.update(bytes.fromhex(lane.pin(p)))
        assert len(runs)==200
        a,b,c=np.sum([r["calls"] for r in runs],axis=0).tolist()
        gain=np.array([r["gain"] for r in runs])
        variance=float(gain[:,:2,2].min(1).var(ddof=1))
        results[label]=dict(rows=rows,units=n,foldSizes=counts.get(label),permuted=a,
             confounded=b,recovered=c,variance=variance,passed=max(a,b)<=10 and a+b<=18 and c>=185,
             plantedGain=gain[:,:,2].mean(0).tolist(),chain=chain.hexdigest())
    return dict(perCell=200,design="synthetic equal-cluster Gaussian loss",
                rivals=["surface","approval","matched rank"],cells=results)


def compute(root,plan,unit,controls):
    assert unit=="TP296-cal-B" and "TP296-bind-B" in plan["parents"]
    studies=lane.read(root/"results/TP296-bind-B.json")["result"]["studies"]
    counts={k:studies[k]["sizes"] for k in ("S2","S3")}
    return run(root,unit,controls.check,{k:(sum(v),sum(v)) for k,v in counts.items()}|B,counts)


def compute_w(root,unit,check):
    assert unit=="TP296-cal-W" and (root/"results/TP296-bind-W.json").is_file()
    return run(root,unit,check,W,{})
