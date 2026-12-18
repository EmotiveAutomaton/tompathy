"""TP210. Reuse TP193's immutable reader prefix and the cached need encoder only."""
import gzip
import hashlib
import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from scipy.special import expit

REG45='22e90646c03230dd8c00fe1cb98ff38149adc445467fd11c8050916ca8fcfbb9'
Q5745='f9c457ebe7889baacfb7c115feed2257c9bcac40a4a434e72b16d409036f8d95'
LABELS45='contact order status family approval curiosity tranquility competition savings indep food health power romance honor serenity idealism rest acceptance'.split()


def partitions45(widths):
    i=np.repeat(np.arange(len(widths)),widths)
    j=np.arange(len(i))-np.repeat(np.r_[0,np.cumsum(widths)[:-1]],widths)
    return [(use,np.r_[0,np.cumsum(np.bincount(i[use]))[:-1]]) for use in
            (j<widths[i]//2,j>=widths[i]//2,j%2==0,j%2==1)]


def gaps45(x,y,parts):
    links=[]
    for use,start in parts:
        a=x[use];b=y[use,None]
        def sums(z):
            return np.add.reduceat(z,start,axis=0)
        n=np.diff(np.r_[start,len(a)])[:,None]
        u=sums(a);v=sums(b)
        cov=sums(a*b)-u*v/n
        den=np.sqrt(np.maximum(0,sums(a*a)-u*u/n)*np.maximum(0,sums(b*b)-v*v/n))
        links.append(np.divide(cov,den,out=np.full_like(cov,np.nan),where=den>1e-12))
    def result(mask):
        def cor(a,b):
            a,b=[q[mask]-q[mask].mean(0) for q in (a,b)]
            return np.sum(a*b,axis=0)/np.sqrt(np.sum(a*a,axis=0)*np.sum(b*b,axis=0))
        return cor(*links[:2])-cor(*links[2:])
    return result


def made45(widths,check):
    # A single generic readout per simulated writer. Fixed direct link, changing common cause.
    idx=np.repeat(np.arange(len(widths)),widths)
    n=len(idx);parts=partitions45(widths)
    pos=(np.arange(n)-np.repeat(np.r_[0,np.cumsum(widths)[:-1]],widths))/(widths[idx]-1)*2-1
    labels=['fixed','subject drift','subject change','coupling .10','coupling .20','coupling .30']
    vals=[]
    for i in range(100):
        check()
        rng=np.random.default_rng(i)
        link=rng.normal(0,.12,len(widths))[idx]
        delta=rng.choice([-1.,1.],len(widths))[idx]
        topic,x,noise=rng.normal(size=(3,n))
        y=link*x+noise+.5*topic
        z=np.column_stack((x+.3*topic,x+(.3+.45*pos*delta)*topic,
                           x+(.3+.45*np.sign(pos)*delta)*topic))
        out=list(gaps45(z,y,parts)(slice(None)))
        for a in [.1,.2,.3]:
            out.append(gaps45(z[:,[0]],y+a*pos*delta*x,parts)(slice(None))[0])
        vals.append(out)
    return [[k,*np.quantile(a,[.5,.025,.975]).tolist()] for k,a in zip(labels,np.array(vals).T)]


def later45(w,root,check,name):
    from rapid_nulls import heads
    start=time.monotonic()
    parent=root/'TP193-drift.json'
    require_pin(parent,'c097e32ffe5a89510e4270cf488021009d86d4e865e34c38b71cced47c3857ea')
    prev=lane.read(parent)['result']
    obs=np.array([prev['results'][k]['gap'] for k in LABELS45])
    job=w/'jobs/Q57'
    require_pin(job/'done.json',Q5745);info=lane.read(job/'done.json')
    require_pin(job/'opening-keys.json',info['orderPin'])
    keys=dict(lane.read(job/'opening-keys.json'))
    roster=w/'week42/rosters/blogs-852.jsonl.gz'
    require_pin(roster,prev['rosterPin'])
    with gzip.open(roster,'rt') as f:wanted={json.loads(z)['id'] for z in f}
    caps=w/'copies/blog-order.jsonl.gz'
    require_pin(caps,'e11fd8c64bc579495271a3d7096fa26a5ed53ed56ab931a5b275e60e3f531785')
    with gzip.open(caps,'rt') as f:groups=[[k for k in row if k in wanted] for row in map(json.loads,f)]
    groups=[g for g in groups if g]
    widths=np.array(list(map(len,groups)))
    assert len(groups)==852 and widths.sum()==138829 and widths.min()>=40
    meta=dict(parentPin=lane.pin(parent),writers=len(groups),median=float(np.median(obs)))
    if name=='TP210-made':
        rows=made45(widths,check)
        return dict(meta,rows=rows,rises=bool(np.all(np.diff([x[1] for x in rows[-3:]])<0)),seconds=time.monotonic()-start)
    order=[k for g in groups for k in g]
    parts=partitions45(widths)
    h=hashlib.sha256();scores={}
    with (w/'jobs/Q85/hs/B-features/rows.jsonl').open('rb') as f:
        for i in range(prev['prefixRows']):
            line=f.readline();h.update(line);a=json.loads(line)
            if a['id'] in wanted:scores[a['id']]=a['values'][0]
    assert h.hexdigest()==prev['prefixPin']
    y=np.array([scores[k] for k in order],float)
    if name=='TP210-gap':
        import io
        path=w/'week41/inputs/relative-opening-days.npz'
        require_pin(path,'f9c0cce37c87c1a095dae20dda346b3d78c27d6e079ef98cd90206da8a37b134')
        raw=w.parent/'week-20261122/Q24-roster-a.jsonl.gz'
        require_pin(raw,'dd5579d130c2fa4b415e862c17aca6574cc78e7ec460d3c4fc45e542e60277fd')
        with np.load(path) as a:days=a['days'].astype(int)
        with gzip.open(raw,'rt') as f:dates=dict(zip((r[0] for group in map(json.loads,f) for r in group),days,strict=True))
        gap=[]
        for g in groups:
            z=np.array([dates[k] for k in g]);m=len(g)//2
            assert np.all(np.diff(z)>=0)
            gap.append(float(np.median(z[m:])-np.median(z[:m])))
    cache=w/'week41/rotation-inputs/blog-tag-vectors'
    models=w.parent/'week-20261122/models'
    require_pin(models.parent/'registration.json',REG45)
    require_pin(models/'tags.npz',lane.read(models.parent/'registration.json')['models']['tags.npz'])
    with np.load(models/'tags.npz') as a:weights,bias=a['weights'],a['bias']
    x=np.empty((124171,384),np.float32);tags=np.empty((124171,19));ix={}
    for file,pin in sorted(info['batches'].items()):
        if len(ix)%2048==0:check()
        require_pin(job/'batches'/file,pin)
        with np.load(job/'batches'/file) as r,np.load(cache/file) as z:
            assert str(z['source'])==pin and str(z['registration'])==REG45 and np.array_equal(r['id'],z['id'])
            s=len(ix);ids=r['id'].tolist()
            x[s:s+len(ids)]=z['x'];tags[s:s+len(ids)]=r['tags'];ix.update({k:s+i for i,k in enumerate(ids)})
    assert len(ix)==124171 and np.max(np.abs(expit(x@weights.T+bias)-tags))<=1e-5
    take=np.array([ix[keys[k]] for k in order])
    measure=gaps45(tags[take],y,parts)
    error=float(np.max(np.abs(measure(slice(None))-obs)))
    if not np.isfinite(error) or error>1e-7:raise ValueError('Parent reconstruction')
    if name=='TP210-gap':
        a=np.array(gap)
        rows=[[float(a[t].min()),float(a[t].max()),len(t),float(np.median(measure(t))),*measure(t).tolist()] for t in np.array_split(np.argsort(a,kind='stable'),3)]
        return dict(meta,rows=rows,tags=LABELS45,error=error,seconds=time.monotonic()-start)
    draws=[]
    for i in range(200):
        check();p=root/f'tp210-rot-{i}.json'
        if not p.exists():
            z=expit(x@heads(weights,'TP210','rot',i).T+bias)
            lane.write(p,dict(pin=meta['parentPin'],i=i,gaps=gaps45(z[take],y,parts)(slice(None)).tolist()))
        data=lane.read(p);assert data['pin']==meta['parentPin'] and data['i']==i
        draws.append(data['gaps'])
    assert np.isfinite(draws).all()
    rows=[[k,float(value),*np.quantile(z,[.025,.5,.975]).tolist()] for k,value,z in zip(LABELS45,obs,np.array(draws).T)]
    rows.append(['median',meta['median'],*np.quantile(np.median(draws,axis=1),[.025,.5,.975]).tolist()])
    return dict(meta,rows=rows,error=error,seconds=time.monotonic()-start)
