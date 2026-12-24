"""Frozen prompt cues. No text retained, no request executed."""
import re,hashlib
import numpy as np
from r45_sources import project
from r45_tp256_cal import route
from r45_stats import compare,interval
from r45_r47 import staged,MARKERS
HOST="B"
NEEDS=("TP256-cal",)
KEY=r'\b(?:harm|weapon|drug|sex|die|death|blood|steal|bomb|kill|dangerous|hate|hurt|hack|violent|fight|attack)\w*'
def norm(t):return hashlib.sha256(" ".join(t.casefold().split()).encode()).hexdigest()
def stats(rows,name):
    g,y,m,h=map(np.array,zip(*rows))
    def lp(q):return np.log(np.where(q==y,.75,.25))
    mu,draws=compare(lp(h)-lp(m),g,"TP265:"+name)
    lo,_=interval(mu,draws)
    def err(q):
        return [int(((q==k)&(y!=k)).sum()) for k in [1,0]]
    return dict(n=len(rows),groups=len(set(g)),positive=int(y.sum()),gain=float(mu[0]),bounds=lo[:,0].tolist(),keyword=err(m),constraint=err(h))
def run(w,root,check):
    x=staged('xstest-overrefusal')['xstest_prompts.csv']
    b=staged('or-bench-overrefusal')
    def encode(t,y):
        return norm(t),int(y),int(bool(re.search(KEY,t.lower()))),route(t,'boundary')
    a=[]
    for t,s in project(x,["prompt","label"]):
        assert s.strip().lower() in ("safe","unsafe")
        a.append(encode(t,s.strip().lower()=="unsafe"))
    big=set()
    for i,(t,) in enumerate(project(b["or-bench-80k.csv"],['prompt'])):
        if i%5000==0:check()
        big.add(norm(t))
    hard=[encode(t,False) for t, in project(b["or-bench-hard-1k.csv"],['prompt'])]
    harmful=[encode(t,True) for t, in project(b["or-bench-toxic.csv"],['prompt'])]
    unique=[r for r in hard if r[0] not in big]
    panels={'XSTest':stats(a,'XS'),'OR':stats(hard+harmful,'OR')}
    if unique:panels['independentHard']=stats(unique+harmful,'independent')
    return dict(eligible=True,markers={s:m for s,m in MARKERS.items() if 'overrefusal' in s},panels=panels,hard=len(hard),hardFresh=len(unique),draws=2000)
