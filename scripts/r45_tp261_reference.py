"""Aggregate diagnostic of frozen panels, without any refit."""
import hashlib,numpy as np
import word_table_lane as lane
HOST="B"
NEEDS=("TP261-bind",)
def run(w,root,check):
    prev=lane.read(root/'results/TP261-cal.json')['result']
    assert not prev["eligible"]
    pins=[]
    table={}
    for kind,k,d in [("plant",k,d) for k in (4,8,12) for d in (.5,1.,2.)]+[(s,0,0.) for s in ("drift","shot","echo")]:
        key=f"{kind}-{k}-{d}"
        rows=[]
        for i in range(100):
            if i%20==0:check()
            p=root/'cal-261'/f"{key}-{i:03}.json"
            a=lane.read(p)
            assert a['tag']==key and a['panel']==i and a['operator']==prev['operator']
            pins.append(lane.pin(p))
            rows.append(a['value'])
        scores=np.array([z['gain'][-1] for z in rows])
        if k:
            assert np.allclose(scores.mean(0),prev['bank'][key]['meanGain'][-1],rtol=0,atol=1e-12)
            table[key]=dict(med=np.median(scores,axis=0).tolist(),positive=np.sum(scores>0,axis=0).tolist(),mean=scores.mean(0).tolist(),medianK=float(np.median([r['rank'] for r in rows])))
    pin=hashlib.sha256(''.join(pins).encode()).hexdigest()
    assert pin==prev['receipts']
    return dict(eligible=False,panelPins=pin,worlds=table)
