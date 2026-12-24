"""Bind PRISM using its recorded categorical suffix, not shorthand labels."""
import json,hashlib
from collections import defaultdict,Counter
from r45_sources import checked

HOST="B"
NEEDS=("TP257-roster",)
def run(w,root,check):
    prompts=defaultdict(set)
    categories=Counter()
    writers=set()
    p=next(x for x in checked("prism") if x.stem=="conversations")
    with p.open("rb") as stream:
        for line in stream:
            x=json.loads(line)
            c=x["conversation_type"]
            if c not in {"values guided","controversy guided","unguided"}:raise ValueError("category")
            categories[c]+=1
            if c=="unguided":continue
            t=" ".join((x["opening_prompt"] or "").casefold().split())
            if t:
                prompts[hashlib.sha256(t.encode()).hexdigest()].add(x["user_id"])
                writers.add(x["user_id"])
    many=[v for v in prompts.values() if len(v)>1]
    return dict(eligible=len(prompts)>=400,categories=dict(categories),distinctPrompts=len(prompts),users=len(writers),enoughSameOpeningUsers=len(many)>=400,multiOpenings=len(many) if len(many)>=11 else None)
