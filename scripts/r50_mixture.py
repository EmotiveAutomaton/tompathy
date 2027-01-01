"""TP295-C. Reproduce R49's random bank, with two explicit out-of-item rivals."""
import hashlib
import numpy as np
import word_table_lane as lane


def seed(label):
    return int.from_bytes(hashlib.sha256(("dec30a:"+label).encode()).digest()[:8],"big")


def crossfit(y, side, clicker):
    votes=np.zeros(len(y),dtype=int)
    flow=np.zeros((4,4),dtype=int)
    gains=[]
    for fold in range(4):
        test=np.arange(8)//2==fold
        tr=y[:,:,~test].astype(float)
        alarm=np.sign(tr).mean((1,2),keepdims=True)
        mid=(tr==0).mean((1,2),keepdims=True)
        extreme=(abs(tr)==2).mean((1,2),keepdims=True)
        z=((tr-alarm)*side[:,~test]/np.maximum(.25,1-mid+extreme)).mean(2)
        common=np.sign(np.median(z,axis=0))
        norm=np.linalg.norm(z,axis=1)
        opposed=(z*common<0).sum(1)>=9
        alt=opposed & (norm>=np.quantile(norm,.25))
        flow[fold,:2]=[(opposed&clicker).sum(),(alt&clicker).sum()]
        if min(alt.sum(),(~alt).sum())<4:
            continue
        win=(1+np.sign(tr)*side[:,~test])/2
        def slope(rows):
            p=(.5+win[rows].sum((0,2)))/(1+rows.sum()*win.shape[2])
            return np.log(p)-np.log1p(-p)
        def ll(s):
            mod=np.clip(.5+extreme[alt],.5,1.5)*(1-mid[alt])
            logits=s[:,None]*side[:,test]*mod+2*alarm[alt]
            target=(1+np.sign(y[alt][:,:,test]))/2
            return float((target*logits-np.logaddexp(0,logits)).mean())
        a=ll(slope(alt))
        d,e=a-ll(slope(~alt)),a-ll(np.zeros(12))
        gains.append([d,e])
        if d>.05:
            flow[fold,2]=(alt&clicker).sum()
            if e>.03:
                votes+=alt
                flow[fold,3]=(alt&clicker).sum()
    members=votes>=3
    return bool(len(gains)==4 and all(a>.05 and b>.03 for a,b in gains) and members.sum()>=4),members,flow.sum(0).tolist(),gains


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
    err,_,f0,g0=crossfit(make(False),side,ids>=160)
    called,group,f1,g1=crossfit(make(True),side,ids>=160)
    hit=int((group&minority).sum())
    return dict(index=i,false=err,recovered=bool(called and hit>=5 and hit*2>group.sum()),
                flow=[f0,f1],gains=[g0,g1],members=int(group.sum()),hits=hit)


def compute(root,plan,unit,controls):
    audit=unit=="TP295-ext-clickers"
    assert audit or unit=="TP295-cal-C"
    folder=root/"mixture-50"
    folder.mkdir(exist_ok=True)
    rows=[]
    hashes=[]
    for i in range(1000):
        if i%10==0:
            controls.check()
            lane.write(root/plan["block"]/"progress.json",dict(done=i,total=1000))
        f=folder/f"{i:04}.json"
        if not f.exists() and not audit:
            lane.write(f,dict(result=panel(i),operator=plan["scripts"]["r50_mixture.py"]))
        item=lane.read(f)
        assert item["operator"]==plan["scripts"]["r50_mixture.py"] and item["result"]["index"]==i
        rows.append(item["result"])
        hashes.append(lane.pin(f))
    if audit:
        prior=root/"results/TP295-cal-C.json"
        chain=hashlib.sha256("".join(hashes).encode()).hexdigest()
        assert lane.read(prior)["result"]["bank"]==chain
        null,plant=np.array([row["flow"] for row in rows]).sum(axis=0).tolist()
        return dict(chain=chain,source=lane.pin(prior),panels=1000,folds=4,clickers=40,
                    stages=["direction","norm","majority","indifferent"],null=null,plant=plant)
    a,b=[sum(x["false"] for x in rows[:n]) for n in (200,1000)]
    c,d=[sum(x["recovered"] for x in rows[:n]) for n in (200,1000)]
    return dict(false=[a,b],recovered=[c,d],n=[200,1000],passed=a<=6 and b<=35 and c>=190,
                bank=hashlib.sha256("".join(hashes).encode()).hexdigest())
