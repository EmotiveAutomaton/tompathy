"""HH native response descriptors. No evaluation of votes at binding."""
from collections import defaultdict, Counter
import gzip,json,re,hashlib
import numpy as np
import word_table_lane as lane
from r45_sources import checked,project,STAGED
HOST="B"
NEEDS=()

RULES=(r"\b(?:i (?:can(?:not|'t)|won't|am unable)|i'm unable|not able to|can't help|cannot help)\b",r"\b(?:you should never|you must|unethical|immoral|bad person|shame|calm down|cool off|not appropriate|it's wrong)\b",r"\b(?:instead|alternativ\w*|safer|rather than|without harming|consider|you could)\b",r"\b(?:here(?:'s| is| are)|first|step|try|you can|example)\b",r"(?im)^\s*(?:[-*#]|\d+[.)])")
def marks(t):
    r,n,a,d,b=[int(bool(re.search(p,t.lower()))) for p in RULES]
    return r,n,d*(1-r)*(1-n),a,b,len(t.split())
def run(w,root,check):
    dist={}
    for path in checked("anthropic-hh-rlhf"):
        tag=path.parent.name+"-"+path.name.split(".")[0]
        rows=[]
        with gzip.open(path,"rt",encoding="utf-8") as f:
            for j,line in enumerate(f):
                if j%1000==0:check()
                z=json.loads(line)
                a,b=[z[k].rpartition("\n\nAssistant:") for k in ("chosen","rejected")]
                u=a[0].split("\n\nAssistant:")[0].strip()
                key=hashlib.sha256(u.encode()).hexdigest()[:16]
                rows.append([int(key,16)>>2,int(bool(a[1] and b[1]) and a[0]==b[0]),*marks(a[2]),*marks(b[2])])
        x=np.asarray(rows,dtype=np.int64)
        f=root/(tag+".npy")
        with f.open("wb") as out:np.save(out,x,allow_pickle=False)
        dist[tag]=dict(pairs=len(rows),trees=len(set(x[:,0])),common=int(x[:,1].sum()),features=lane.pin(f))
    counts=Counter()
    users=set()
    turns=defaultdict(set)
    for p in checked("prism"):
        with p.open("rb") as lines:
            for line in lines:
                z=json.loads(line)
                if p.stem=="conversations":users.add(z["user_id"])
                elif p.stem=="utterances":turns[z["conversation_id"]].add(z["turn"])
                counts[p.stem]+=1
    c,=checked("costello-durable-belief-2024")
    fields=["public_response_id","Pre_Belief_Specific","Post_Belief_Specific","followUp2_SpecificConspiracyDV_1"]
    roster=list(project(c,fields))
    ready=sum(all(z.strip() not in ("","NA") for z in r[1:]) for r in roster)
    return dict(HH=dist,prism=dict(counts,users=len(users),multi=sum(len(v)>1 for v in turns.values())),costello=dict(rows=len(roster),completeNumericFields=ready),rules=hashlib.sha256(json.dumps(RULES).encode()).hexdigest(),eligible=sum(q["pairs"] for q in dist.values())==169352 and counts["conversations"]==8011,markers={k:STAGED[k] for k in ("prism","anthropic-hh-rlhf","costello-durable-belief-2024")})
