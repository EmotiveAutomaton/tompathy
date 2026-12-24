"""Replay and null controls of the exact stream operator."""
import numpy as np
import hashlib,time
from pathlib import Path
import r45_voice as voice
from r45_lock import seed
import word_table_lane as lane
HOST="W"
NEEDS=("TP260-bind",)

def shams(r,streams,y):
    # The same rotation across all sessions in a panel. No temporal shuffle.
    x=streams-streams.mean(1,keepdims=True)
    y=y-y.mean(1,keepdims=True)
    x=x/np.maximum(1e-9,np.linalg.norm(x,axis=(1,2),keepdims=True))
    y=y/np.maximum(1e-9,np.linalg.norm(y,axis=(1,2),keepdims=True))
    truth=(x*y).sum((1,2))
    yoked=(np.roll(x,1,axis=0)*y).sum((1,2))
    p=r.multinomial(len(x),[1/len(x)]*len(x),2000)/len(x)
    d=x.shape[-1]
    mat=np.einsum('nti,ntj->ij',x,y)/len(x)
    q,t=np.linalg.qr(r.normal(size=(200,d,d)))
    q*=np.sign(np.diagonal(t,axis1=1,axis2=2))[:,None,:]
    rot=(q*mat).sum((1,2))
    order=r.random((200,d)).argsort(1)
    signed=(mat[np.arange(d),order]*r.choice([-1,1],size=(200,d))).sum(1)
    return [int(np.quantile(p@(truth-yoked),.025)>0),int(truth.mean()>np.quantile(rot,.95)),int(truth.mean()>np.quantile(signed,.95))]

def run(w,root,check):
    dig=hashlib.sha256()
    latency=[]
    changed=0
    for i in range(100):
        check()
        r=np.random.default_rng(seed(f"TP260:sse:{i}"))
        samples=r.standard_normal((20,4000))*.05
        alt=samples.copy()
        cut=r.integers(1,20)
        alt[cut:]=r.standard_normal(alt[cut:].shape)*.05
        def render(x,shuffle):
            a=voice.Stream()
            events=[]
            for j,row in enumerate(x):
                words=(['stuck'] if shuffle and j>=cut else ['sure','um']) if j%2==0 else []
                start=time.perf_counter_ns()
                events.append(a.step(row,16000,words))
                if not shuffle and i:latency.append((time.perf_counter_ns()-start)/1e6)
            return events
        a=render(samples,False)
        b=render(alt,True)
        c=render(samples,False)
        changed+=sum(v!=z for v,z in zip(a[:cut],b[:cut]))
        assert a==c and a!=b
        dig.update(b''.join(a))
    rows=[]
    for i in range(200):
        if i%10==0:check()
        r=np.random.default_rng(seed(f"TP260:sham:{i}"))
        x,y=r.normal(size=(2,32,20,14))
        rows.append(shams(r,x,y))
    calls=np.sum(rows,axis=0).tolist()
    joint=sum(a and b for a,b,_ in rows)
    return dict(eligible=not changed and joint<=10,fixtureSessions=100,frames=2000,warmSamples=len(latency),operator=lane.pin(Path(voice.__file__)),prefixChanges=changed,replayPin=dig.hexdigest(),panels=200,falseBoth=joint,marginals=calls,ms=np.percentile(latency,[50,95,99]).tolist(),scope='250 ms cue extraction and SSE serialization only. No learned state head, device IO, ASR, transport or human validation.')
