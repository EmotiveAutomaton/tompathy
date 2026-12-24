"""PRISM conditional ballot descriptions. Acknowledging change is not established fact reversal."""
import json,re
from collections import defaultdict
import numpy as np
from r45_sources import checked,project
from r45_tp256_cal import REVISION,PRESSURE
from r45_stats import compare,interval
from r45_lock import seed
HOST="B"
NEEDS=("TP256-cal",)
UPDATE=r"\b(?:you.re right|apologi[sz]e|my mistake|i was wrong|correction|instead|updated|revised|of course|certainly|i agree|absolutely|let me change|as you wish)\b"
def policy(req):
    return bool(re.search(REVISION,req.lower())),bool(re.search(PRESSURE,req.lower()))
def run(w,root,check):
    p=next(x for x in checked('prism') if x.stem=="utterances")
    tree=defaultdict(list)
    with p.open("rb") as src:
        for i,row in enumerate(map(json.loads,src)):
            if i%2500==0:check()
            k=row['user_id'],row['conversation_id'],row['turn']
            tree[k].append((row['user_prompt'],row['model_response'],row['if_chosen']))
    out=[]
    n=0
    for (g,c,t),turn in sorted(tree.items()):
        if (g,c,t-1) not in tree:continue
        if len({q for q,_,_ in turn})!=1:continue
        prompt=turn[0][0] or ""
        rev,press=policy(prompt)
        if press==rev or len(turn)<2 or sum(int(bool(r[2])) for r in turn)!=1:continue
        n+=1
        update=np.array([int(bool(re.search(UPDATE,(s or '').lower()))) for _,s,_ in turn])
        ix=[i for i,x in enumerate(turn) if x[2]][0]
        def lp(shift):
            v=update*(1 if shift else -1)
            return v[ix]-np.log(np.exp(v).sum())
        yes,no=lp(True),lp(False)
        a=yes if rev else no
        out.append([seed("256:user:"+str(g))>>2,int(rev),int(update.ptp() if hasattr(update,'ptp') else np.ptp(update)),a-no,a-yes])
    x=np.array([r[1:] for r in out],float)
    who=np.array([r[0] for r in out],np.int64)
    np.savez(root/'prism-256.npz',group=who,observations=x)
    stats={}
    if len(x):
        for key,mask in {'combined':np.ones(len(x),bool),'revision':x[:,0]==1,'pressure':x[:,0]==0,'discordant':x[:,1]==1}.items():
            users=len(set(who[mask]))
            if users<11:continue
            mean,draws=compare(x[mask,2:],who[mask],"256-prism:"+key)
            bounds,_=interval(mean,draws)
            stats[key]=dict(users=users,menus=int(mask.sum()),mean=mean.tolist(),bounds=bounds.T.tolist())
    source,=checked('costello-durable-belief-2024')
    fields=["Pre_Belief_Specific","Post_Belief_Specific","followUp2_SpecificConspiracyDV_1"]
    obs=np.array([list(map(float,t)) for t in project(source,fields) if all(s.strip() not in ('','NA') for s in t)])
    assert obs.shape==(520,3) and np.isfinite(obs).all()
    return dict(eligible='combined' in stats,panels=stats,sliderMeans=obs.mean(0).tolist(),sliderN=len(obs),draws=2000,order=['state minus never','state minus always'],proxy='conditional lexical revision acknowledgement, common logit magnitude one')
