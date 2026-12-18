"""Only return the 894 G66 codes. Verify both rosters on the workstation before use."""
import json
import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40_gpu import hash_ids
from w39_week42_r44_gpu import roster
from w39_week42_r44_gate import compare


def values45(w,job,check):
    assert job in ('G66','G67')
    root=w/'jobs'/job
    receipt=lane.read(root/'done.json')
    require_pin(root/'input-binding.json',receipt['sourcePin'])
    proof=lane.read(root/'input-binding.json')
    items,kind,src=roster(w,job,check)
    folder=root/('W-'+kind)
    require_pin(folder/'rows.jsonl',receipt['arm']['rowsPin'])
    require_pin(folder/'protocol.json',receipt['arm']['protocolPin'])
    assert src==proof['source'] and len(items)==receipt['rows']==proof['rows']
    assert hash_ids(i['id'] for i in items)==proof['orderPin']==receipt['orderPin']
    assert hash_ids(lane.string_pin(i['text']) for i in items)==proof['textPin']
    field,allowed=('clarity',('CLEAR','UNCLEAR')) if job=='G66' else ('talk',('YES','NO'))
    out=[]
    with (folder/'rows.jsonl').open('rb') as file:
        for i,(item,line) in enumerate(zip(items,file,strict=True)):
            z=json.loads(line);value=z['values']
            if z['id']!=item['id'] or z['index']!=i or z['binding']!=receipt['arm']['protocolPin']:
                raise ValueError('Reader input binding')
            if value is not None and (set(value)!={field} or value[field] not in allowed):
                raise ValueError('Reader output grammar')
            out.append(value[field] if value is not None else None)
    assert len(out)-out.count(None)==receipt['arm']['valid']
    return out


def codes45(w,check):
    data=values45(w,'G66',check)
    assert len(data)==894
    return json.dumps(data,separators=(',',':')).encode('ascii')


def classify45(fits):
    answers=[]
    for fit in fits:
        for k,limit in [('SHAME',35.4),('SADNESS',-7.)]:
            iv=fit[k]['interval']
            if iv is None:
                answers.append('could not say');continue
            lo,hi=iv['lo'],iv['hi']
            if limit<0:lo,hi=-hi,-lo
            answers.append('met' if lo>0 else 'against' if hi<0 else
                           'missed' if hi<abs(limit) else 'could not say')
    return ('met' if all(x=='met' for x in answers) else 'against' if 'against' in answers else
            'missed' if 'missed' in answers else 'could not say')


def confirm45(w,check):
    from w39_week42_negotiation16 import project,successors
    from w39_week42_r44_pairs import operator
    from w39_week42_blocks import writer_halves
    from w39_week42_crossing import cross_half,NEG16
    assert lane.read(w/'cards/TP207-bind/result.json')['rises']
    codes=values45(w,'G67',check)
    src=w.parent/'readers/data/casino/data/casino.json'
    require_pin(src,lane.read(w/'cards/TP198-bind/result.json')['sourcePin'])
    rows,ann=project(src.read_text('utf8'))
    raw=np.array([np.nan if a is None else int(a=='YES') for a in codes])
    y=np.array([np.nan if a is None else int('small-talk' in a) for a in ann])
    assert len(rows)==len(raw)==11919
    gate=compare(raw,y)
    labelled={a[0] for a,s in zip(rows,ann) if s is not None}
    assert len(labelled)==396
    meta=dict(gate=gate,annotated=int(np.isfinite(y).sum()),
              gateMissing=int(np.sum(np.isfinite(y)&~np.isfinite(raw))),
              readerPin=lane.pin(w/'jobs/G67/done.json'))
    if gate['kappa'] is None or gate['kappa']<.60:
        return dict(meta,closed='Agreement below .60 or undefined')
    labels=[None if z[0] in labelled or not np.isfinite(v) else int(v) for z,v in zip(rows,raw)]
    pairs=successors(rows,labels)
    ix,obs=map(np.array,zip(*pairs))
    path=w/'leg40/inputs/Q62-source'
    require_pin(path/'done.json',lane.read(w/'cards/TP197-bind/result.json')['tables']['Q62'])
    person=np.array([(i,s) for i,_,s,_ in rows])
    ten=[];start=0
    for k,pin in sorted(lane.read(path/'done.json')['batches'].items()):
        check();require_pin(path/k,pin)
        with np.load(path/k) as a:
            block=a['ten'];assert np.array_equal(a['who'],person[start:start+len(block)])
            ten.append(block);start+=len(block)
    score=np.vstack(ten)
    assert score.shape==(11919,10) and np.isfinite(score).all()
    cl=person[ix,0];speaker=cl*2+person[ix,1]
    assert not set(cl)&labelled
    half=writer_halves(list(map(str,range(1030))))[cl]
    turn=np.array([rows[i][1] for i in ix])
    readings={k:score[ix,j] for j,k in enumerate(NEG16,4) if k in ('SADNESS','SHAME')}
    op,proof=operator(w,'workstation')
    tables=[cross_half(op,half==h,obs,speaker,readings,{'turn':turn},check,cl) for h in (0,1)]
    return dict(meta,links=len(ix),dialogues=len(set(cl)),qualification=proof,
                tables=tables,word=classify45(tables))
