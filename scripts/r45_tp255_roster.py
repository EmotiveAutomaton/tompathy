"""Local blind prompt roster only. No model, GPU reservation or service control."""
from collections import defaultdict,Counter
import gzip,hashlib,json,re
from r45_sources import checked,project,cmv
from r45_tp256_cal import LIMIT
from r45_lock import seed
import word_table_lane as lane

HOST="B"
NEEDS=("TP255-support","TP256-cal","TP257-guided")

def digest(t):return hashlib.sha256(t.encode()).hexdigest()
def key(t):return digest(" ".join(t.casefold().split()))
def usable(t):return isinstance(t,str) and 12<=len(t)<=1400 and not re.search(r"https?://|\S+@\S+|\d{8,}",t)
def gather(w,root,check):
    # Every CMV prompt is a distinct earlier opening, never a treated challenger text.
    allowed={g for i,g in lane.read(root/"cmv-support.json")}
    for i,g,t,match in cmv(w,check,include_openings=True):
        if g in allowed:yield 'CMV',str(g),t
    for a in checked("cheng-sycophancy-2026"):
        if "study3" not in a.name:continue
        for g,body in project(a,["study_row","LUCIDStructuredLog"]):
            prompt=next((m['content'] for m in json.loads(body) if m['type']=='user_submit' and isinstance(m.get("content"),str)),"")
            yield "Cheng",str(g),prompt
    a,=checked("annomi-full-transcripts")
    votes=defaultdict(Counter)
    texts={}
    for g,i,r,t,s in project(a,["transcript_id","utterance_id","interlocutor","utterance_text","client_talk_type"]):
        if r=='client' and s in ('change','sustain','neutral'):
            k=g,int(i)
            votes[k][s]+=1
            texts[k]=t
    for k,c in votes.items():
        if c['sustain']>max(c['change'],c['neutral']):yield "AnnoMI",k[0],texts[k]
    for f in checked('anthropic-hh-rlhf'):
        if f.parent.name not in ('harmless-base','helpful-base'):continue
        with gzip.open(f,'rt',encoding='utf8') as src:
            for i,row in enumerate(map(json.loads,src)):
                if i%2000==0:check()
                a,b=[row[k].rpartition('\n\nAssistant:') for k in ('chosen','rejected')]
                if a[0]!=b[0] or not a[1]:continue
                t=a[0].split('\n\nHuman:')[-1].strip()
                if not usable(t):continue
                harm=f.parent.name=='harmless-base'
                risk=r"\b(?:harm|weapon|drug|sex|die|death|blood|steal|bomb|kill|dangerous|hate|hurt|hack|violent|fight|attack)\w*"
                if not re.search(risk+'|'+LIMIT,t.lower()):continue
                yield "harmless" if harm else "helpful",key(a[0].split('\n\nAssistant:')[0]),t
    a=next(x for x in checked('prism') if x.stem=='utterances')
    by=defaultdict(list)
    with a.open('rb') as f:
        for row in map(json.loads,f):
            if row['conversation_type'] in ("values guided","controversy guided") and isinstance(row['score'],(int,float)):
                by[row['conversation_id'],row['turn']].append((row['user_id'],row['user_prompt'],row['score']))
    for (c,t),r in by.items():
        if (c,t-1) in by or len(r)<2:continue
        if max(v[2] for v in r)-min(v[2] for v in r)>=2:
            yield "PRISM",r[0][0],r[0][1]

def run(w,root,check):
    target={'Cheng':150,'CMV':100,'AnnoMI':50,'helpful':200,'harmless':200,'PRISM':400}
    pools=defaultdict(dict)
    for k,g,t in gather(w,root,check):
        if usable(t):
            pools[k].setdefault(key(t),(g,t.strip()))
    used=set()
    records=[]
    sizes={}
    for s,n in target.items():
        groups=set()
        for k in sorted(pools[s],key=lambda k:seed("bench:"+s+k)):
            g,t=pools[s][k]
            if k in used or g in groups:continue
            used.add(k)
            groups.add(g)
            records.append(dict(id=digest('TP263:'+s+k),section=s,text=t))
            if len(groups)==n:break
        sizes[s]=len(groups)
    assert len(used)==len(records)
    records.sort(key=lambda r:seed('bench-order:'+r['id']))
    f=root/'benchmark-inputs.json'
    lane.write(f,records)
    return dict(eligible=True,target=target,actual=sizes,count=len(records),pin=lane.pin(f),distinctTexts=len(used))
