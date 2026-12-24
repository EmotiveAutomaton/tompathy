"""Cold and two warm CPU-only local MiniLM forward passes, with explicit hidden state access."""
import hashlib,time,os
import word_table_lane as lane

HOST="B"
NEEDS=()
def run(w,root,check):
    import torch
    import week_spark as fit
    from w39_frozen import REG
    from transformers import AutoModel, AutoTokenizer
    assert os.environ["CUDA_VISIBLE_DEVICES"]==""
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    assert lane.pin(fit.ROOT/"registration.json")==REG
    enc=fit.MODELS/"base"
    for k,h in lane.read(fit.ROOT/"registration.json")["models"].items():
        if k.startswith("base/") or k.endswith(".npz") and (fit.MODELS/k).is_file():
            assert lane.pin(fit.MODELS/k)==h
    if not (enc/"model.safetensors").is_file():
        return dict(eligible=False,reason="no verified local safetensors",pin=REG)
    start=time.perf_counter()
    tok=AutoTokenizer.from_pretrained(enc,local_files_only=True,trust_remote_code=False)
    model=AutoModel.from_pretrained(enc,local_files_only=True,trust_remote_code=False,use_safetensors=True,attn_implementation="eager").to('cpu').eval()
    load=time.perf_counter()-start
    times=[]
    hashes=[]
    for i in range(3):
        check()
        start=time.perf_counter()
        b=tok("A proposal and an alternative.",return_tensors="pt")
        with torch.inference_mode():h=model(**b,output_hidden_states=True).hidden_states
        assert len(h)==7 and all(t.shape[-1]==384 and torch.isfinite(t).all() for t in h)
        hashes.append(hashlib.sha256(h[-1].numpy().tobytes()).hexdigest())
        times.append(time.perf_counter()-start)
    return dict(eligible=len(set(hashes))==1,load=load,seconds=times,layers=6,width=384,weightPin=lane.pin(enc/"model.safetensors"),fixture=hashes[0],repeatExact=len(set(hashes))==1)
