"""Independent session-level support check."""
from collections import defaultdict
from r45_sources import checked,project
from r45_conversation import social
HOST="B"
NEEDS=("TP262-cal",)
def run(w,root,check):
    check()
    p,=checked('annomi-full-transcripts')
    turns=defaultdict(dict)
    for g,i,role,t in project(p,["transcript_id","utterance_id","interlocutor","utterance_text"]):
        row=({'therapist':1,'client':0}[role],t)
        assert turns[g].setdefault(int(i),row)==row
    table={k:[r[j] for j in sorted(r)] for k,r in turns.items()}
    return dict(eligible=True,source='AnnoMI',metrics=social(table,'AnnoMI'),sessions=len(table),folds=5,draws=2000)
