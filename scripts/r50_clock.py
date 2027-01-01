"""Synthetic-only 250 ms prefix and full ASGI response checks."""
import base64
import json
from pathlib import Path
import secrets
from time import perf_counter_ns

import numpy as np
from cones import CORE
from fastapi.testclient import TestClient
from tompathy_engine.serve.app import create_app
from tompathy_engine.serve.r45_voice import Stream as Base
from undertoms import Stream, PROMPTS
from r50_lock import seed
import word_table_lane as lane


def signal(rng,i):
    phase=np.arange(4000)*(2*np.pi/16000)*rng.uniform(90,345)
    x=rng.uniform(.02,.26)*np.sin(phase)+rng.normal(0,.012,len(phase))
    return (x if i%15 else np.zeros_like(x)).astype("<f4")


def unpack(data):
    assert data.startswith(b"event: hud-frame\ndata: ") and data.count(b"event:")==1
    return json.loads(data.split(b"data: ",1)[1])


def direct(prefix):
    # Independent prefix reference using dense arrays rather than the online deque.
    frames=[p["voice26"] for p in prefix]
    features=np.array([[z["level"],z["pitchHz"]/450.,z["voiced"],z["warmth"],z["quiet"],
                        z["pitchSlope"]/450.,z["peak"],z["crossings"],z["levelSpread"],z["flatness"]]
                       for z in frames])
    change=np.diff(features,axis=0,prepend=features[:1])
    x=np.array([[r["channels"][c] for c in CORE] for r in prefix])+change
    p=np.exp(x-x.max(1,keepdims=True))
    p=p[-4:]/p[-4:].sum(1,keepdims=True)
    origin=p[:-1,0].mean() if len(p)>1 else None
    return np.r_[change[-1],p[-1],p.max(0),np.count_nonzero(np.diff(p.argmax(1))),
                 origin if origin is not None else -1.,max(0,origin-p[-1,0]) if origin is not None else -1.]


def vector(state):
    return np.r_[state["featureDelta"],state["closing"],state["peak"],state["switches"],
                 -1. if state["seekingRest"] is None else state["seekingRest"],
                 -1. if state["seekingDrop"] is None else state["seekingDrop"]]


def benchmark(root,check):
    rng=np.random.default_rng(seed("clock:prefix"))
    folder=root/"controls/TP293-cal-stream"
    folder.mkdir(exist_ok=True,parents=True)
    errors=np.zeros((391,20))
    leaks=0
    for example in range(391):
        if example%5==0:
            check()
        online,base=Stream(),Base()
        prefix=[]
        for i in range(20):
            args=signal(rng,i),16000,[("try","help","wrong","um","sure","fear")[i%6]]
            state=unpack(online.step(*args))["undertoms"]
            prefix.append(unpack(base.step(*args)))
            leaks+=state["upstream"] not in PROMPTS
            errors[example,i]=np.abs(vector(state)-direct(prefix)).max()
    assert np.isfinite(errors).all()
    rng=np.random.default_rng(seed("clock:microphone"))
    token=secrets.token_hex(32)
    timing=[]
    dropped=0
    with TestClient(create_app(token=token,research_hud=True),base_url="http://127.0.0.1:8360",
                    client=("127.0.0.1",1122),headers={"Authorization":"Bearer "+token}) as client:
        for n in range(100):
            check()
            sid=secrets.token_hex(16)
            for i in range(10):
                x=signal(rng,i+1)
                t=perf_counter_ns()
                sample=dict(pcm=base64.b64encode(x.tobytes()).decode(),
                            words=[dict(word="support",endMs=(i+1)*250)])
                response=client.post("/v1/undertoms/stream",json=dict(
                    frames=[sample],startMs=i*250,session=sid,finish=i==9,format="f32le",rate=16000))
                body=response.content
                timing.append(perf_counter_ns()-t)
                if response.status_code!=200 or body.count(b"event: hud-frame")!=1:
                    dropped+=1
                    continue
                row=unpack(body)
                dropped+=int(row["endMs"]!=(i+1)*250)
                state=row["undertoms"]
                assert len(state["colors"])==10 and len(set(state["colors"]))==10
                assert not state["qualified"] and len(state["bands"])==6
                leaks+=state["upstream"] not in PROMPTS
    assert len(timing)==1000 and errors.size==7820
    assert all(not any(label.lower() in s.lower() for label in CORE) for s in PROMPTS)
    p=folder/"observations.npz"
    with p.open("xb") as f:
        np.savez(f,prefix=errors,nanoseconds=np.array(timing,dtype=np.int64))
    median,p95=np.percentile(timing,[50,95])/1e6
    return dict(timing=len(timing),prefix=errors.size,maximum=float(errors.max()),p95Ms=float(p95),
                medianMs=float(median),over50=sum(t>=50000000 for t in timing),dropped=dropped,
                leaks=leaks,pin=lane.pin(p),transport="ASGI in-process, synthetic signal",
                empirical=False,passed=bool(p95<50 and errors.max()<=1e-12 and not leaks and not dropped))
