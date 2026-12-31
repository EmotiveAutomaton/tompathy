"""TP288. Out-of-item ordered Bradley-Terry comparison on paired controls."""
import hashlib
import numpy as np

import word_table_lane as lane
from r49_lock import seed


def crossfit(y, side):
    # Last axis contains independent items. Each adjacent pair changes polarity.
    assert y.shape[1:]==(12,8) and side.shape==(12,8)
    votes=np.zeros(len(y),dtype=int)
    deltas=[]
    opposed=0
    for fold in range(4):
        test=np.arange(8)//2==fold
        tr=y[:,:,~test].astype(float)
        te=y[:,:,test].astype(float)
        # Alarm shifts which displayed option is chosen. Map ties to half credit.
        alarm=np.sign(tr).mean((1,2),keepdims=True)
        mid=(tr==0).mean((1,2),keepdims=True)
        extreme=(abs(tr)==2).mean((1,2),keepdims=True)
        scale=np.maximum(.25,1-mid+extreme)
        z=((tr-alarm)*side[:,~test]/scale).mean(2)
        common=np.sign(np.median(z,axis=0))
        alt=((z*common)<0).sum(1)>=8
        if alt.sum()<4 or (~alt).sum()<4:
            deltas.append(0.)
            continue
        a=z[alt].mean(0)
        b=z[~alt].mean(0)
        if (a*b<0).sum()<8 or a@b>=0:
            deltas.append(0.)
            continue
        opposed+=1
        # Half credit for ties in both models, same shrinkage on both arms.
        win=(1+np.sign(tr)*side[:,~test])/2
        def slope(rows):
            p=(.5+win[rows].sum((0,2)))/(1+win[rows].shape[0]*win.shape[2])
            return np.log(p)-np.log1p(-p)
        def ll(s):
            mod=np.clip(.5+extreme, .5,1.5)*(1-mid)
            logits=s[:,:,None]*side[:,test]*mod+2*alarm
            target=(1+np.sign(te))/2
            return (target*logits-np.logaddexp(0,logits)).mean((1,2))
        rival=ll(slope(slice(None))[None,:])
        gain=ll(np.where(alt[:,None],slope(alt),slope(~alt)))-rival
        votes+=alt
        deltas.append(float(gain.mean()))
    members=votes>=3
    return bool(opposed==4 and members.sum()>=4 and min(deltas)>0),members,deltas


def panel(i):
    rng=np.random.default_rng(seed(f"TP288-mixture-cal:{i}"))
    ids=rng.permutation(200)
    minority=ids<10
    side=rng.choice([-1,1],(12,4,1))*np.array([1,-1])
    side=side.reshape(12,8)
    offset=rng.normal(0,.47,(200,1,1))
    mid=rng.uniform(.08,.7,(200,1,1))
    far=rng.uniform(.8,3.8,(200,1,1))
    noise=rng.logistic(size=(200,12,8))
    click=rng.integers(-2,3,size=(40,12,8))
    direction=rng.choice([-1,1],(1,12,1))
    def make(plant):
        signal=direction*np.where((minority & plant)[:,None,None],-1,1)
        v=offset+noise+2.6*signal*side
        y=np.sign(v)*((abs(v)>mid).astype(int)+(abs(v)>far))
        y[ids>=160]=click
        return y
    err,_,nd=crossfit(make(False),side)
    called,group,pd=crossfit(make(True),side)
    match=int((group&minority).sum())
    return dict(index=i,false=err,recovered=bool(called and match>=5 and match*2>group.sum()),
                nullDelta=nd,plantDelta=pd,members=int(group.sum()),hits=match)


def compute(root,plan,unit,controls):
    assert unit=="TP288-mixture-cal" and "TP288-bind" in plan["parents"]
    folder=root/"mixture"
    folder.mkdir(exist_ok=True)
    rows=[]
    hashes=[]
    for i in range(1000):
        if i%10==0:
            controls.check()
            lane.write(root/plan["block"]/"progress.json",dict(done=i,total=1000))
        f=folder/f"{i:04}.json"
        if not f.exists():
            lane.write(f,dict(result=panel(i),operator=plan["scripts"]["r49_mixture.py"]))
        item=lane.read(f)
        assert item["operator"]==plan["scripts"]["r49_mixture.py"] and item["result"]["index"]==i
        rows.append(item["result"])
        hashes.append(lane.pin(f))
    a,b=[sum(x["false"] for x in rows[:n]) for n in (200,1000)]
    c,d=[sum(x["recovered"] for x in rows[:n]) for n in (200,1000)]
    return dict(false=[a,b],recovered=[c,d],n=[200,1000],passed=a<=6 and b<=35 and c>=190,
                bank=hashlib.sha256("".join(hashes).encode()).hexdigest())
