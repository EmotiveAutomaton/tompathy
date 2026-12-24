"""ESConv role-labelled support windows."""
from pathlib import Path
import os
import word_table_lane as lane
from r45_conversation import social
HOST="W"
NEEDS=("TP262-bind",)
def run(w,root,check):
    p=Path(os.environ["SOUNDING_LINE_DATA_ROOT"])/"open/esconv/raw/ESConv.json"
    assert lane.pin(p)==lane.read(root/'results/TP262-bind.json')['result']['supportPin']
    table={}
    for i,r in enumerate(lane.read(p)):
        if i%100==0:check()
        table[i]=[({'seeker':0,'supporter':1}[a['speaker']],a['content']) for a in r['dialog']]
    return dict(eligible=True,source='ESConv',metrics=social(table,'ESConv'),sessions=len(table),folds=5,draws=2000)
