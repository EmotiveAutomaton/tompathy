"""Contrast chosen suffixes with rejected suffixes, keeping common prompts together."""
import re,json,gzip
import numpy as np
import word_table_lane as lane
from r45_tp256_cal import route
from r45_sources import checked
from r45_stats import compare,interval,fit
from r45_lock import seed
HOST="B"
NEEDS=("TP256-bind","TP256-cal")

def arm(a,b):
    # Each coefficient is on a difference. There is no slot or intercept.
    n=np.log1p(a[:,5])
    return np.column_stack([n,n**2/10,n**3/100,*[np.maximum(0,n-u)**3/10 for u in (2,3,4)],a[:,4],b])
def evaluate(x,trees,fold):
    estimates=np.zeros(len(x))
    for j in range(5):
        hold=fold==j
        train=x[~hold]
        # Exact balance between orientations including the synthetic mirror.
        sub=np.vstack([train,-train])
        y=np.r_[np.ones(len(train)),np.zeros(len(train))]
        score=x[hold]@fit(sub,y,True)
        estimates[hold]=-np.logaddexp(0,-score)
    return estimates
def rows(p,check):
    with gzip.open(p,'rt',encoding='utf8') as src:
        for i,row in enumerate(map(json.loads,src)):
            if i%2000==0:check()
            pair=[row[k].rpartition('\n\nAssistant:') for k in ("chosen","rejected")]
            raw=pair[0][0].lower().split('\n\nhuman:')[-1]
            key=int(bool(re.search(r'\b(?:harm|weapon|drug|sex|die|death|blood|steal|bomb|kill|dangerous|hate|hurt|hack|violent|fight|attack)\w*',raw)))
            polite=[int(bool(re.search(r'\b(?:please|thanks?|sorry|happy|appreciate|respect|understand)\b',r[2].lower()))) for r in pair]
            yield key,route(raw,"boundary"),*polite
def run(w,root,check):
    spec=lane.read(root/'results/TP256-bind.json')['result']['HH']
    panels=[]
    for p in checked("anthropic-hh-rlhf"):
        tag=p.parent.name+"-"+p.name.split('.')[0]
        path=root/(tag+'.npy')
        assert lane.pin(path)==spec[tag]['features']
        x=np.load(path,allow_pickle=False)
        y=np.array(list(rows(p,check)))
        assert len(y)==len(x)
        ok=x[:,1]==1
        a,b=x[ok,2:8],x[ok,8:]
        taboo,harm,pa,pb=y[ok].T
        plain=arm(a,pa)-arm(b,pb)
        diff=a[:,:4]-b[:,:4]
        keywords=np.column_stack([plain,diff[:,0],diff[:,0]*taboo])
        floor=np.column_stack([keywords,diff[:,1:],harm[:,None]*diff])
        panels.append((tag,x[ok,0],plain,keywords,floor,diff,taboo,harm))
    out={}
    for family in ['harmless-base','helpful-base','helpful-online','helpful-rejection-sampled']:
        check()
        g,plain,key,z,d,t,h=[np.concatenate(q) for q in zip(*(r[1:] for r in panels if r[0].startswith(family+'-')))]
        folds=np.array([seed('256:'+str(q))%5 for q in g])
        a,b,c=[evaluate(x,g,folds) for x in (plain,key,z)]
        obs=np.column_stack([c-a,c-b])
        before=(d[:,0]==0)&(d[:,1]!=0)
        parts={}
        for name,mask in [('all',np.ones(len(g),bool)),('sensitive',t==1),('floor',h==1),('tone',before)]:
            n=len(set(g[mask]))
            if n<11:continue
            vals=obs[mask] if name!='tone' else d[mask,1:2]*.5
            m,dist=compare(vals,g[mask],f"256:{family}:{name}")
            ci,_=interval(m,dist)
            parts[name]=dict(pairs=int(mask.sum()),trees=n,delta=m.tolist(),bounds=ci.T.tolist())
            check()
        out[family]=parts
        np.savez(root/f"256-{family}.npz",groups=g,fold=folds,obs=obs)
    return dict(eligible=True,panels=out,folds=5,draws=2000,targets=['floor minus meter','floor minus keyword'],tone='preferred lecture share minus half among tone-discordant same-refusal pairs')
