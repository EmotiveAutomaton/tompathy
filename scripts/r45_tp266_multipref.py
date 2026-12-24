"""Read the released, static and scoped MultiPref projection."""
from collections import defaultdict
import json,os
from pathlib import Path
import word_table_lane as lane
from r45_tp266_dices import disagreement
HOST="W"
NEEDS=()
MANIFEST="282f85332650a0bf48b0d027713784b5601a87755dd5ad7f8752e8ff14fab86a"
def run(w,root,check):
    p=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])/'open/multipref'
    assert lane.pin(p/'MANIFEST.json')==MANIFEST
    f=p/'raw/MultiPref-Train.jsonl'
    assert lane.pin(f)=="6532cdfa3e1c983d9b2541eb5c76e23d70a07acd5cb03c38306ea69c2d0eebaf"
    panels=[defaultdict(lambda:defaultdict(set)) for _ in range(3)]
    keys=set()
    categories=defaultdict(set)
    with f.open('rb') as lines:
        for i,row in enumerate(map(json.loads,lines)):
            if i%300==0:check()
            key=row['comparison_id']
            assert key not in keys
            keys.add(key)
            for label in ('normal_worker_annotations','expert_worker_annotations'):
                block=row[label] or []
                if isinstance(block,str):block=json.loads(block)
                if isinstance(block,dict):block=list(block.values())
                for v in block:
                    rater=v['evaluator']
                    val=v['overall_pref']
                    if rater is None or val is None:continue
                    value=str(val)
                    categories[value].add(rater)
                    panels[0][key][rater].add(value)
                    why=any(v.get(q+'_checked_reasons') for q in ('helpful','harmless','truthful'))
                    panels[1 if why else 2][key][rater].add(value)
    out={k:disagreement(tab,'TP266-'+k) for k,tab in zip(['all','checked','unchecked'],panels)}
    return dict(eligible=out['all']['eligible'],categories=sum(len(v)>=11 for v in categories.values()),metrics=out,manifest=MANIFEST,comparisons=len(keys),draws=2000)
