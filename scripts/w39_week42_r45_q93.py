"""Q93 follows the Q85 release, using only held Spark material and the Q80/Q81 reader."""
import json
import zipfile
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40_gpu import hash_ids
from w39_week41_gpu import talk_reader_key

ROSTER='691b06755f749a84758e6bce4d3cb496061ce6e75cfbd39014ce24abc249878e'
ORDER='91b13cc829a7d357fcbf0e5732023c083c44248c39d97827dde4effad1a30d2e'
BIND='ea6df4869faff12f032093a639b0a48019a9a888c9984be60eff15eb4a33c0c9'


def q93(week,check):
    from day_archive_jobs import AREA,FILES,WIKI
    root=week/'week42/part-two-20261216'
    require_pin(root/'TP208-count.json',BIND)
    require_pin(root/'Q93-order.json',ROSTER)
    keys=lane.read(root/'Q93-order.json')
    if len(set(keys))!=44216 or len(keys)!=44216 or hash_ids(keys)!=ORDER:
        raise ValueError('Unread order differs')
    prior=[]
    for job in ['Q80','Q81']:
        dest=week/'jobs'/job
        p=dest/'B-features/protocol.json'
        require_pin(p,lane.read(dest/'done.json')['arms']['B-features']['protocolPin'])
        rec=lane.read(p);rec.pop('inputPin');prior.append(rec)
    if prior[0]!=prior[1]:
        raise ValueError('Earlier calls differ')
    from w39_rate import protocol
    prompt,schema,_=protocol('features')
    model,digest=lane.MODELS['B']
    if prior[0]!=dict(model=model,digest=digest,prompt=prompt,schema=schema,think=False,
                      options=dict(temperature=0,seed=23,num_ctx=4096,num_predict=256,num_thread=3)):
        raise ValueError('Reader changed')
    archive=AREA/WIKI
    require_pin(archive,FILES[WIKI])
    wanted=set(keys);texts={}
    with zipfile.ZipFile(archive) as z,z.open('wiki-corpus/utterances.jsonl') as f:
        for i,item in enumerate(map(json.loads,f)):
            if i%4096==0:check()
            k=talk_reader_key(item['id'])
            if k in wanted:
                if k in texts:raise ValueError('Repeated key')
                texts[k]=item['text']
    if set(texts)!=wanted:raise ValueError('Missing edge')
    return [{'id':k,'text':texts[k]} for k in keys]
