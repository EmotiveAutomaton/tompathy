"""Base hidden-state cache. No awards, appraisals or target corpus statistics."""
from pathlib import Path
import hashlib,os,time
import numpy as np
from scipy.special import expit
import word_table_lane as lane
from r45_sources import cmv
HOST="B"
NEEDS=("TP258-spark","TP255-support")
def run(w,root,check):
    import torch
    import week_spark as fit
    from w39_frozen import REG,Q21
    from transformers import AutoModel,AutoTokenizer
    assert not os.environ['CUDA_VISIBLE_DEVICES'] and not torch.cuda.is_available()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    assert lane.pin(fit.ROOT/'registration.json')==REG
    models=lane.read(fit.ROOT/'registration.json')['models']
    for k,h in models.items():
        if k.startswith('base/') or k=='channels.npz':
            check()
            assert lane.pin(fit.MODELS/k)==h
    assert "base/model.safetensors" in models and "channels.npz" in models
    q21=fit.ROOT/'jobs/Q21'
    assert lane.pin(q21/'receipt.json')==Q21
    pp=q21/'pride.npz'
    assert lane.pin(pp)==lane.read(q21/'receipt.json')['outputs']['pride.npz']
    with np.load(pp) as d:pride=d['theta'].ravel()
    prev=root/'cmv-support.json'
    assert lane.pin(prev)==lane.read(root/'results/TP255-support.json')['result']['support']
    wanted={tuple(k) for k in lane.read(prev)}
    rows=[(i,g,t) for i,g,t,m in cmv(w,check) if (i,g) in wanted]
    assert len(rows)==6369 and [(i,g) for i,g,t in rows]==[tuple(k) for k in lane.read(prev)]
    folder=root/'258-base-cmv'
    folder.mkdir(exist_ok=True)
    enc=fit.MODELS/'base'
    tok=AutoTokenizer.from_pretrained(enc,local_files_only=True,trust_remote_code=False)
    model=AutoModel.from_pretrained(enc,local_files_only=True,trust_remote_code=False,use_safetensors=True,attn_implementation='eager').cpu().eval()
    def encode(texts):
        inputs=tok(texts,max_length=128,padding=True,truncation=True,return_tensors='pt')
        with torch.inference_mode():
            states=model(**inputs,output_hidden_states=True).hidden_states
            x=torch.stack([lane.core.pooled(z,inputs.attention_mask,torch) for z in states[1:]],dim=1)
            return x.cpu().numpy()
    digest=[]
    start=time.time()
    pin=lane.pin(Path(__file__))
    for i in range(0,len(rows),32):
        check()
        subset=rows[i:i+32]
        idx,groups,texts=zip(*subset)
        path=folder/f"{i:05}.npz"
        if not path.exists():
            z=encode(list(texts))
            x=z[:,-1]
            ten=np.column_stack((fit.channels(x),expit(x@pride[:-1]+pride[-1])))
            assert z.shape==(len(subset),6,384) and ten.shape==(len(subset),10)
            if not i:
                parity=float(np.max(np.abs(z[:1]-encode([texts[0]]))))
                assert parity<1e-4
            tmp=path.with_suffix('.part')
            with tmp.open('xb') as out:
                np.savez(out,index=idx,groups=groups,states=z,ten=ten,operator=pin,parity=parity)
            tmp.replace(path)
        with np.load(path,allow_pickle=False) as data:
            assert np.array_equal(data['index'],idx) and np.array_equal(data['groups'],groups) and data['operator'].item()==pin
            assert np.isfinite(data['states']).all() and np.isfinite(data['ten']).all()
            parity=float(data['parity'])
        digest.append(lane.pin(path))
        lane.write(root/"TP258-progress.json",dict(done=i+len(subset),seconds=time.time()-start,total=len(rows)))
    return dict(eligible=True,n=len(rows),groups=len(set(g for _,g,_ in rows)),layers=6,width=384,channelWidth=10,model=models['base/model.safetensors'],pin=hashlib.sha256(''.join(digest).encode()).hexdigest(),batchDelta=parity,batches=len(digest))
