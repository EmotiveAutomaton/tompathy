"""TP209 only. Gate first, preserve missingness and leave TP195's original gate closed."""
import json
import time
import numpy as np
from rapid_gpu import require_pin
import word_table_lane as lane
from w39_week42_r44_gate import compare
from w39_week42_r44_clarity import Q92_PIN,LIST_PIN,second_draw


def estimate45(a,b,rng,n=2000):
    # Nonparametric, stratified battle bootstrap. Condition on both agreement counts.
    if not len(a) or not len(b):raise ValueError('No agreeing battle in a stratum')
    p=float(np.mean(a));q=float(np.mean(b))
    draw=rng.binomial(len(a),p,n)/len(a)-rng.binomial(len(b),q,n)/len(b)
    return [p,q,p-q,*np.quantile(draw,[.025,.975]).tolist()]


def calibrate209(left,right,base,check,n):
    # Common win rate from the unconditional count only. Preserve each group's observed size.
    rows=[];wins=[]
    for delta in [0.,.05,.10,.15,.20]:
        p=base+right*delta/(left+right);q=base-left*delta/(left+right)
        hits=0
        for i in range(n):
            if i%5==0:check()
            rng=np.random.default_rng([209,i])
            a=rng.uniform(size=left)<p;b=rng.uniform(size=right)<q
            hits+=int(estimate45(a,b,rng)[3]>0)
        rows.append([delta,n,hits]);wins.append(hits)
    rises=wins==sorted(wins) and wins[-1]>wins[0]
    return dict(rows=rows,rises=rises,opened=rises,
                smallest=next((z[0] for z in rows[1:] if z[2]>=.8*n),None))


def later45(w,root,check,name):
    start=time.monotonic()
    job=w/'jobs/Q92';folder=job/'B-r44_clarity';sel=w/'cards/TP195-list'
    require_pin(job/'done.json',Q92_PIN);require_pin(sel/'result.json',LIST_PIN)
    done=lane.read(job/'done.json')
    require_pin(folder/'rows.jsonl',done['arm']['rowsPin'])
    require_pin(folder/'protocol.json',done['arm']['protocolPin'])
    require_pin(job/'input-binding.json',done['sourcePin'])
    require_pin(sel/'contrasts.json',lane.read(sel/'result.json')['privatePin'])
    require_pin(w/'week42/inputs/arena-second/source.json',lane.read(w/'cards/TP179-draw/result.json')['drawPin'])
    source=lane.read(w/'week42/inputs/arena-second/source.json')
    assert lane.read(job/'input-binding.json')['source']['second']==source['payloadPin']
    incoming=root/'G66-codes.json'
    require_pin(incoming,G66PIN)
    codes=lane.read(incoming)
    assert len(codes)==894 and all(x in (None,'CLEAR','UNCLEAR') for x in codes)
    rows=[json.loads(line) for line in (folder/'rows.jsonl').read_bytes().splitlines()]
    marks=second_draw(rows,done['arm']['protocolPin'],done['orderPin'],source['orderPin'])
    def column(values):
        return np.array([np.nan if a is None else float(a=='UNCLEAR') for a in values])
    b=column([z['values']['clarity'] if z['values'] else None for z in rows[:600]])
    gate=compare(column(codes[:600]),b)
    meta=dict(gate=gate,codePin=G66PIN,listPin=LIST_PIN,other=Q92_PIN)
    if gate['kappa'] is None or gate['kappa']<.60:
        return dict(meta,opened=False,closed='Gate below .60 or undefined',seconds=time.monotonic()-start)
    selected=lane.read(sel/'contrasts.json')
    assert len({k for k,_ in selected})==len(selected)==294
    u=column(codes[600:]);v=column([marks[k] for k,_ in selected])
    a=(u==1)&(v==1);b=(u==0)&(v==0)
    meta.update(bothUnclear=int(a.sum()),bothClear=int(b.sum()),invalid=int((~np.isfinite(u+v)).sum()))
    if not a.any() or not b.any():
        return dict(meta,opened=False,closed='Empty agreement stratum',seconds=time.monotonic()-start)
    if name in ('TP209-cal','TP209-cal-deep'):
        return dict(meta,**calibrate209(int(a.sum()),int(b.sum()),74/294,check,
                    100 if name.endswith('-deep') else 20),seconds=time.monotonic()-start)
    assert name=='TP209-test'
    parent=lane.read(root/'TP209-cal.json')['result']
    assert all(parent[k]==value for k,value in meta.items())
    if not parent['opened']:return dict(meta,closed='No rise',seconds=time.monotonic()-start)
    y=np.array([value for _,value in selected])
    assert sum(y)==74 and np.isin(y,[0,1]).all()
    values=estimate45(y[a],y[b],np.random.default_rng(209))
    _,_,_,lo,hi=values
    m=parent['smallest']
    word='met' if lo>0 else 'against' if hi<0 else 'missed' if m is not None and hi<m else 'could not say'
    return dict(meta,values=values,word=word,margin=m,seconds=time.monotonic()-start)
