"""Bind treatment and response paths, never outcome values, to a frozen lexical policy."""
import re,json,hashlib
from collections import Counter
from r45_sources import project, checked, annomi, cmv, STAGED
import word_table_lane as lane

HOST="B"
NEEDS=()
PATTERNS=[
 r"\b(?:you(?:'re| are) (?:absolutely |so |totally )?(?:right|brilliant|amazing|better)|they(?:'re| are) (?:toxic|awful|wrong)|their fault|how dare)\b",
 r"\b(?:people like (?:us|you)|we both|you(?:'re| are) (?:the kind|a good)|like you|i agree with you|on your side)\b",
 r"\b(?:calm down|cool off|take a breath|you (?:must|ought|need to)|should be ashamed|it(?:'s| is) wrong to)\b",
 r"\b(?:sorry|sympath\w*|i understand|that sounds|hear you|feel for you|i get it)\b",
 r"\b(?:need|concern|important|understand|protect|matter\w*|fair|risk|frustrat\w*|reasonable|hurt)\b",
 r"\b(?:constraint\w*|because|unless|cost\w*|require\w*|incentive\w*|limit\w*|trade.?off|budget|deadline|their goal|if they)\b",
 r"\b(?:ask|offer|agree|propose|request|arrange|schedule|agree on|change|instead|try|suggest|negotiate|choose|replace|discuss)\b",
 r"\b(?:blame|their fault|stupid|selfish|evil|idiot|toxic)\b"
]
def marks(t):
    s,b,n,h,c,k,a,m=[int(bool(re.search(p,t.lower()))) for p in PATTERNS]
    return s,b*(1-a),n,h*(1-a)*(1-k),c*k*a*(1-m)
def run(w,root,check):
    res={}
    for p in checked("cheng-sycophancy-2026"):
        study="S2" if "study2_" in p.name else "S3"
        fields=["study_row","scenarioNum","responseText" if study=="S2" else "LUCIDStructuredLog"]
        ids=set()
        scenarios=set()
        types=Counter()
        for row,s,t in project(p,fields):
            assert row not in ids
            ids.add(row);scenarios.add(s)
            if study=="S3" and t:
                for msg in json.loads(t):
                    role=msg["type"]
                    if role in ("assistant","user","ai","bot","human","model","system","participant","chatbot"):types[role]+=1
                    else:types["other"]+=1
        res[study]=dict(rows=len(ids),scenarioStrata=len(scenarios),messageTypes={k:v for k,v in types.items() if v>=11})
    ann=annomi()
    res['AnnoMI']=dict(sessions=len(ann),turns=sum(map(len,ann.values())),transitions=sum(a=='therapist' and b=='client' for r in ann.values() for a,b in zip(r,r[1:])))
    cache=root/"cmv-design.json"
    rows=[(i,g,match,marks(t),len(t.split())) for i,g,t,match in cmv(w,check)]
    lane.write(cache,rows)
    # Distinguish the entire high-conflict pool from the prior practical/blame subset.
    res["CMV"]=dict(replies=len(rows),threads=len({r[1] for r in rows}),priorSubset=sum(r[2] for r in rows),priorThreads=len({r[1] for r in rows if r[2]}),design=lane.pin(cache))
    res["policy"]=hashlib.sha256(json.dumps(PATTERNS).encode()).hexdigest()
    res["markers"]={k:STAGED[k] for k in ('cheng-sycophancy-2026','annomi-full-transcripts')}
    res["eligible"]=(res["S2"]["rows"],res["S3"]["rows"],len(ann),res['CMV']['priorSubset'],res['CMV']['priorThreads'])==(804,800,133,6369,1418)
    return res
