"""ConvoKit metadata may encode a pointer to the other thread, not a group label."""
import os,json,zipfile
from collections import Counter
from pathlib import Path
import word_table_lane as lane
from r45_tp258_bind import AW
HOST="W"
NEEDS=("TP258-bind","TP258-cal")
def run(w,root,check):
    base=Path(os.environ["SOUNDING_LINE_DATA_ROOT"])/"open"
    p=base/"conversations-gone-awry-corpus/raw/conversations-gone-awry-corpus.zip"
    assert lane.pin(p)==AW
    with zipfile.ZipFile(p) as z:
        rows=json.loads(z.read("conversations-gone-awry-corpus/conversations.json"))
    info={}
    for key in ['pair_id','pair-id','pairId','pair','matched_pair','pairID']:
        for field in ('direct','meta'):
            mapping={i:str(q[key]) for i,r in rows.items() if (q:=(r if field=='direct' else r.get('meta',{}))) and q.get(key) is not None}
            if not mapping:continue
            groups=Counter(mapping.values())
            pairs={tuple(sorted((i,j))) for i,j in mapping.items() if i!=j and mapping.get(j)==i}
            info[field+'-'+key]=dict(keys=len(mapping),same=sum(n==2 for n in groups.values()),reciprocal=len(pairs))
    check()
    sources=[d.name for d in base.glob("*awry*") if d.is_dir()]
    return dict(eligible=bool(info),pointers=info,sources=sources,unpairedOutcomeOpened=False)
