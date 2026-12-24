"""Arena inventory. Project only opaque battle keys. Prior ballot outcomes are not input."""
import csv
import hashlib
import json
import word_table_lane as lane
from r45_sources import AREA,checked
from collections import defaultdict

HOST="B"
NEEDS=()
ORDERS=["4bc7b8f484efcea6b61c4a2f68314b48facb09d293f1d9bba94c6be354fa26b5","700f693427f05fceb5fe5948eca279224b29b47e33c24af75705918e771dec82"]
def run(w,root,check):
    d=AREA/'20261205-r41/arena-human-preference-55k'
    p=d/'STAGED.json'
    assert lane.pin(p)=="1bdcf37a38a66721934145dfa378023f74afe85f5520402faea9106e3bb33b36"
    source=next(t['sha256'] for t in lane.read(p)['files'] if t['path']=='train.csv')
    assert lane.pin(d/'train.csv')==source
    used=set()
    for name,pin in zip(['week41/inputs/arena-expanded','week42/inputs/arena-second'],ORDERS,strict=True):
        f=w/name/'blind.jsonl'
        assert lane.pin(f)==lane.read(f.parent/'source.json')['payloadPin']
        with f.open('rb') as lines:ids=[json.loads(row)['id'] for row in lines]
        assert hashlib.sha256('\n'.join(ids).encode()).hexdigest()==pin and not used.intersection(ids)
        used.update(ids)
    csv.field_size_limit(256*1024*1024)
    keys=set()
    with (d/'train.csv').open(encoding='utf-8-sig',newline='') as f:
        it=csv.reader(f)
        j=next(it).index('id')
        for i,row in enumerate(it):
            if i%2000==0:check()
            keys.add(hashlib.sha256(('R41:TP146:41:'+row[j]).encode()).hexdigest())
    assert len(used)==40000 and used<=keys and len(keys)==57477
    left=sorted(keys-used)
    rooms=defaultdict(set)
    p=next(t for t in checked('prism') if t.stem=='conversations')
    with p.open('rb') as lines:
        for line in lines:
            z=json.loads(line)
            prompt=' '.join((z['opening_prompt'] or '').casefold().split())
            if z['conversation_type'] in ('values','controversy') and prompt:
                rooms[hashlib.sha256(prompt.encode()).hexdigest()].add(z['user_id'])
    return dict(eligible=True,arenaFile=source,draws=ORDERS,remaining=len(left),remainingPin=hashlib.sha256('\n'.join(left).encode()).hexdigest(),prismOpenings=len(rooms),multiUserOpenings=sum(len(v)>1 for v in rooms.values()) if sum(len(v)>1 for v in rooms.values())>=11 else None,measuredOpposition=False)
