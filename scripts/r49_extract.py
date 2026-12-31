"""TP287. Workstation temporal features, no outcomes and no GPU."""
import hashlib
import os
import time
import zipfile
from pathlib import Path

import numpy as np
import word_table_lane as lane
from r45_tp251 import REV, WEIGHT, save
from r45_voice import NAMES, acoustics
from r46_audio import streams, pcm
from r46_vocal import manifest, decode, separate
from r46_vocal_source import projected, audit_directory
from r49_units import source, bank, prior

TESS="e6fed553b10e5c94bd4b4fbdf40f4d8b3a6d4fda855775066b7a301b141ac8ee"
ORDER={"C3b":6996,"C3":1085,"crema":7404,"speech":1440,"song":1012,"care":808,"seamless":1652,"tess":2800}


def weight_bins(frames,length):
    # WavLM base: 400-sample receptive field, 320-sample stride.
    n=(length+1999)//2000
    ix=np.minimum(n-1,(np.arange(frames)*320+200)//2000)
    count=np.bincount(ix,minlength=n)
    assert count.sum()==frames
    return ix,count


def features(x, infer):
    assert len(x)>0 and np.isfinite(x).all()
    means=[]
    support=[]
    for j in range(0,len(x),128000):
        clip=x[j:j+128000]
        layer=infer(clip)
        assert layer.shape[0]==13 and layer.shape[2]==768
        ix,count=weight_bins(layer.shape[1],len(clip))
        values=np.zeros((len(count),13,768),dtype=np.float32)
        np.add.at(values,ix,layer.transpose(1,0,2))
        values/=np.maximum(1,count)[:,None,None]
        means.append(values)
        support.append(count)
    n=len(x)//4000
    a=np.zeros((n,len(NAMES)),dtype=np.float32)
    for t in range(n):
        result=acoustics(x[4000*t:4000*(t+1)].astype(float),16000,[],0.)
        a[t]=[result[key] for key in NAMES]
    states=np.concatenate(means)
    assert np.isfinite(states).all() and np.isfinite(a).all()
    return dict(states=states,support=np.concatenate(support).astype("i2"),acoustic=a,
                samples=np.int64(len(x)),tail=np.int32(len(x)%4000))


def network(w,check):
    import torch
    from transformers import Wav2Vec2FeatureExtractor, WavLMModel
    assert not torch.cuda.is_available()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    path=w.parent/"models/wavlm-base-plus"
    src=lane.read(path/"SOURCE.json")
    assert src["revision"]==REV and src["files"]["pytorch_model.bin"]==WEIGHT
    assert all(lane.pin(path/n)==h for n,h in src["files"].items())
    prep=Wav2Vec2FeatureExtractor.from_pretrained(path,local_files_only=True)
    net,detail=WavLMModel.from_pretrained(path,weights_only=True,local_files_only=True,
                        trust_remote_code=False,output_loading_info=True)
    assert not any(detail.get(k) for k in ("missing_keys","unexpected_keys","mismatched_keys","error_msgs"))
    net.cpu().eval()
    width=stride=1
    for kernel,step in zip(net.config.conv_kernel,net.config.conv_stride,strict=True):
        width+=(kernel-1)*stride
        stride*=step
    assert (width,stride)==(400,320)
    @torch.inference_mode()
    def infer(x):
        check()
        if len(x)<400:
            return np.zeros((13,0,768),dtype="f")
        n=len(x)
        x=np.pad(x,(0,max(0,800-n)))
        raw=net(**prep(x,sampling_rate=16000,return_tensors="pt"),output_hidden_states=True)
        y=torch.stack(raw.hidden_states)[:,0].numpy()
        return y[:,:1+(n-400)//320]
    tone=np.sin(np.arange(16000)*np.pi/40).astype("f")
    assert np.array_equal(infer(tone),infer(tone))
    return infer


def core(w,root,k,check):
    old,inputs=bank(root)
    info=inputs[k]
    member=manifest(source().parent,info["proof"])
    rows=projected(member("wav_manifest.csv"))
    p=member("waveforms.zip")
    index=old/"tp273-wave13"/(k+".json")
    assert lane.pin(index)==prior(root,"TP287-bind")["core"][k]["index"]
    history=lane.read(index)
    assert [r["sha256"] for r in rows]==[e[0] for e in history]
    use=separate([e[1] for e in history],info["intake"]["schemaRepeatCount"])
    with zipfile.ZipFile(p) as z:
        audit_directory(rows,z,channels=(1,) if k=="C3" else (1,2))
        for i,(row,retained) in enumerate(zip(rows,use,strict=True)):
            if not retained:
                continue
            def get(row=row,i=i):
                key,x=decode(z.read(row["member"]),row)
                assert key==history[i][1]
                return x
            yield k,str(i),history[i][1],get


def sources(w,root,check):
    for k in ("C3b","C3"):
        yield from core(w,root,k,check)
    for name,member,load in streams(w,check,verify_ids=True):
        yield name,member,hashlib.sha256(member.encode()).hexdigest(),lambda get=load,n=member,k=name:pcm(n,get(),ids=k=="care")
    d=source()/"tess-e8h2mf"
    assert lane.pin(d/"MANIFEST.json")==TESS
    p=d/"raw/TESS-pcm.zip"
    assert lane.pin(p)=="cc2e64bb332458e6eecd76f7a02711ccdf3f7aaa8057d94c0b25d9878b7aae0e"
    import pyarrow.csv as pc
    table=pc.read_csv(d/"wav_manifest.csv",read_options=pc.ReadOptions(use_threads=False),
                      convert_options=pc.ConvertOptions(include_columns=["member","sha256"])).to_pylist()
    with zipfile.ZipFile(p) as z:
        for row in table:
            def get(r=row):
                body=z.read(r["member"])
                assert hashlib.sha256(body).hexdigest()==r["sha256"]
                return pcm(r["member"],body)
            yield "tess",row["member"],row["sha256"],get


def extract(w,root,check):
    assert os.name=="nt" and os.environ["CUDA_VISIBLE_DEVICES"]=="-1"
    assert prior(root,"TP287-bind")["model"]==WEIGHT
    check()
    started=time.monotonic()
    infer=network(w,check)
    out=Path(__file__).resolve().parent.parent
    db=root/"wave125"
    db.mkdir(exist_ok=True)
    signature=lane.pin(Path(__file__))
    done=0
    panels={}
    from itertools import groupby
    for tag,it in groupby(sources(w,root,check),key=lambda rec:rec[0]):
        assert tag in ORDER and tag not in panels
        start=time.monotonic()
        folder=db/tag
        folder.mkdir(exist_ok=True)
        notes=[]
        ticks=0
        for i,(_,name,identity,get) in enumerate(it):
            check()
            f=folder/f"{i:05}.npz"
            sig=hashlib.sha256((signature+WEIGHT+tag+identity+name).encode()).hexdigest()
            if not f.exists():
                x=get()
                save(f,signature=sig,**features(x,infer))
            with np.load(f,allow_pickle=False) as z:
                assert z["signature"].item()==sig
                n=int(z["samples"])
                assert z["states"].shape==((n+1999)//2000,13,768)
                assert z["acoustic"].shape==(n//4000,26)
                assert int(z["tail"])==n%4000
                ticks+=n//4000
            notes.append([sig,lane.pin(f),n])
            done+=1
            if done<=2 or done%10==0:
                lane.write(out/"progress.json",dict(source=tag,completed=i+1,sourceTotal=ORDER[tag],
                          done=done,total=sum(ORDER.values()),ticks=ticks,seconds=time.monotonic()-started))
        assert len(notes)==ORDER[tag],(tag,len(notes))
        p=folder/"index.json"
        if not p.exists():
            lane.write(p,notes)
        assert lane.read(p)==notes
        panels[tag]=dict(index=lane.pin(p),rows=len(notes),ticks=ticks,seconds=time.monotonic()-start)
        lane.write(out/"panels.json",panels)
    assert set(panels)==set(ORDER)
    return dict(panels=panels,n=done,layers=13,resolution=125,acoustic=250,causal=False,
                names=NAMES,unavailable=NAMES[-4:],labels=False,weights=WEIGHT,operator=signature)
