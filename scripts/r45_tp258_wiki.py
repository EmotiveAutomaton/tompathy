"""Freeze two opening utterances per conversation, no outcome access or held evaluation."""
import gc
import hashlib
import json
import os
from collections import defaultdict
from pathlib import Path
import time
import zipfile

import numpy as np
import word_table_lane as lane
from r45_tp258_bind import AW

HOST = "W"
NEEDS = ("TP258-pairs", "TP258-cal")


def openings(check):
    name = "conversations-gone-awry-corpus"
    path = Path(os.environ["SOUNDING_LINE_DATA_ROOT"])/"open"/name/"raw"/(name+".zip")
    assert lane.pin(path) == AW
    histories = defaultdict(list)
    with zipfile.ZipFile(path) as archive:
        mapping = {k:str(r["pair_id"]) for k,r in json.loads(archive.read(name+"/conversations.json")).items()}
        assert len(mapping)==4188 and all(k!=v and mapping[v]==k for k,v in mapping.items())
        with archive.open(name+"/utterances.jsonl") as f:
            for i,u in enumerate(map(json.loads,f)):
                if not i%500:check()
                if not u["meta"]["is_section_header"]:
                    histories[u["conversation_id"]].append((u["timestamp"], i, u["speaker"], u["text"], u["meta"]["comment_has_personal_attack"]))
    rows=[]
    for k,v in sorted(mapping.items()):
        if k>v:continue
        pair=[]
        for q in (k,v):
            h=sorted(histories[q])
            if len(h)<3 or h[0][2]==h[1][2] or any(x[4] or not x[3].strip() or not x[2] for x in h[:2]):
                break
            pair.append((q, k, h[0][3],h[1][3]))
        if len(pair)==2:rows.extend(pair)
    assert len(rows)>=22 and len(set(r[1] for r in rows))*2==len(rows)
    return rows


def freeze(w, root, tag, info, rows, order, check):
    import torch
    from transformers import AutoTokenizer,AutoModel
    folder=w.parent/("readers/models" if tag in ("base","minilm") else "preview-readers")/tag
    manifest=folder/("intake.json" if tag in ("base","minilm") else "manifest.json")
    assert lane.pin(manifest)==info["manifest"]
    digests=lane.read(manifest)["files"]
    for f in ("model.safetensors","tokenizer.json","config.json","tokenizer_config.json"):
        check()
        assert lane.pin(folder/f)==digests[f]
    assert digests["model.safetensors"]==info["weights"]
    tok=AutoTokenizer.from_pretrained(folder,local_files_only=True,trust_remote_code=False)
    if tok.pad_token_id is None:tok.pad_token=tok.eos_token
    assert tok.pad_token_id is not None
    tok.padding_side="right"
    tok.truncation_side="right"
    model=AutoModel.from_pretrained(folder,local_files_only=True,trust_remote_code=False,
                                    use_safetensors=True,attn_implementation="eager").cpu().eval()
    if hasattr(model.config,"use_cache"):model.config.use_cache=False
    @torch.inference_mode()
    def encode(texts):
        x=tok(texts,return_tensors="pt",padding=True,truncation=True,max_length=64)
        hidden=model(**x,output_hidden_states=True).hidden_states
        assert len(hidden)==1+info["depth"]
        mask=x.attention_mask.unsqueeze(-1).float()
        return torch.stack([(z.float()*mask).sum(1)/mask.sum(1) for z in hidden[1:]],dim=1).numpy()
    folder=root/"258-wiki"/tag
    folder.mkdir(parents=True,exist_ok=True)
    hashes=[]
    t=time.monotonic()
    identity=hashlib.sha256((lane.pin(Path(__file__))+order+info["manifest"]).encode()).hexdigest()
    for i in range(0,len(rows),8):
        check()
        batch=rows[i:i+8]
        file=folder/f"{i:06}.npz"
        ids=[r[0] for r in batch]
        shape=(len(batch),2,info["depth"],info["width"])
        if not file.exists():
            texts=[s for r in batch for s in r[2:]]
            z=encode(texts).reshape(shape)
            assert np.isfinite(z).all()
            if not i:
                delta=float(np.max(np.abs(encode([texts[0]])[0]-z[0,0])))
                if delta>1e-3:raise ValueError("Padding discrepancy")
            tmp=file.with_suffix(".part")
            with tmp.open("xb") as f:
                np.savez(f,ids=ids,values=z,identity=identity,delta=delta)
            tmp.replace(file)
        with np.load(file,allow_pickle=False) as data:
            assert np.array_equal(data['ids'],ids) and data["identity"].item()==identity
            assert data['values'].shape==shape and np.isfinite(data["values"]).all()
            delta=float(data["delta"])
        hashes.append(lane.pin(file))
        lane.write(root/"TP258-wiki-progress.json",dict(encoder=tag,done=i+len(batch),total=len(rows),
                   seconds=time.monotonic()-t,batchDelta=delta))
    return dict(pin=hashlib.sha256("".join(hashes).encode()).hexdigest(),batches=len(hashes),
                seconds=time.monotonic()-t,delta=delta,model=info["weights"],layers=info["depth"])


def run(w,root,check):
    import torch
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    assert os.environ.get('CUDA_VISIBLE_DEVICES')=="-1" and not torch.cuda.is_available()
    profiles=lane.read(root/"results/TP258-bind.json")["result"]["encoders"]
    rows=openings(check)
    pin=hashlib.sha256(json.dumps(rows,ensure_ascii=False).encode()).hexdigest()
    done={}
    for tag in ("minilm","base","qwen","smol"):
        if profiles[tag]["eligible"]:
            check()
            done[tag]=freeze(w,root,tag,profiles[tag],rows,pin,check)
            gc.collect()
    return dict(eligible=bool(done),encoders=done,n=len(rows),pairs=len(rows)//2,order=pin)
