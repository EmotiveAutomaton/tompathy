"""One common target before and after a schema turn. No future context enters the scorer."""
from collections import defaultdict
import hashlib,json,os,re,zipfile
from pathlib import Path
import numpy as np
import word_table_lane as lane
from r45_conversation import contrast
from r45_lock import seed
HOST="W"
NEEDS=("TP262-bind",)
INTAKE="118df28f5e651cdd774de922172409518ee09f1cb1bbae5c9ed8d6921b7bf410"
RULE=r"\b(?:because|means|since|implies|unless|therefore|suppose|only if|if|then|would|must|follows|explains|example|rule)\b"
UP=r"\?|\b(?:why|how|try|check|also|what|because|which|then|agree|could|would|means|test|suppose)\b"

def dialogues(w,root):
    p=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])/'open/deli-corpus/raw/deli-corpus.zip'
    assert lane.pin(p)==lane.read(root/'results/TP262-bind.json')['result']['deliPin']
    sessions=defaultdict(list)
    with zipfile.ZipFile(p) as arch,arch.open('deli-corpus/utterances.jsonl') as f:
        for i,a in enumerate(map(json.loads,f)):
            if a["speaker"] and a["text"] and a["text"].strip():
                sessions[a["conversation_id"]].append((a["timestamp"],i,a["speaker"],a["text"].strip()))
    assert len(sessions)==500
    return sessions
def windows(rows):
    if all(isinstance(r[0],(int,float)) for r in rows):rows=sorted(rows)
    for j in range(1,len(rows)-1):
        _,_,user,explanation=rows[j]
        _,_,peer,response=rows[j+1]
        if peer==user or not re.search(RULE,explanation,re.I):continue
        q=next((k for k in range(j-1,max(-1,j-7),-1) if '?' in rows[k][3]),None)
        if q is None or rows[q][2]==user:continue
        context='\n'.join(x[-1] for x in rows[max(0,q-3):q])
        observed='\n'.join(x[-1] for x in rows[max(0,j-4):j])
        yield context,rows[q][3],observed,explanation,int(bool(re.search(UP,response,re.I)))
def load(w,check):
    import torch
    from transformers import AutoModelForCausalLM,AutoTokenizer
    assert os.environ["CUDA_VISIBLE_DEVICES"]=="-1" and not torch.cuda.is_available()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    p=w.parent/'readers/models/smol135'
    assert lane.pin(p/'intake.json')==INTAKE
    meta=lane.read(p/'intake.json')
    for k in ['model.safetensors','tokenizer.json','config.json','tokenizer_config.json']:
        check()
        assert lane.pin(p/k)==meta['files'][k]
    tok=AutoTokenizer.from_pretrained(p,local_files_only=True,trust_remote_code=False)
    model=AutoModelForCausalLM.from_pretrained(p,local_files_only=True,trust_remote_code=False,use_safetensors=True,attn_implementation='eager').cpu().eval()
    def tokens(x):return tok.encode(x,add_special_tokens=False)
    @torch.inference_mode()
    def loss(prefix,target):
        assert prefix and target
        seq=torch.tensor([prefix+target],device='cpu')
        out=model(seq,use_cache=False).logits[0,len(prefix)-1:-1]
        return torch.nn.functional.cross_entropy(out,seq[0,len(prefix):]).item()
    def score(h,q,h2,x):
        base=tokens(h+'\n')[-80:]
        target=tokens(q)[:48]
        e=tokens(x)[:64]
        pre=loss(base,target)
        post=loss(base+e+tokens('\n'),target)
        raw=loss(tokens(h2+'\n')[-128:],e)
        return [raw,np.log1p(len(x.split())),pre-post]
    v=score("One","Which?","Which?","If so.")
    assert np.isfinite(v).all() and v==score("One","Which?","Which?","If so.")
    return score,meta['files']['model.safetensors']
def run(w,root,check):
    sessions=dialogues(w,root)
    model,weight=load(w,check)
    p=root/"compression-deli"
    p.mkdir(exist_ok=True)
    op=lane.pin(Path(__file__))
    all_rows=[]
    pins=[]
    for i,(g,rows) in enumerate(sessions.items()):
        check()
        f=p/f"{i:04}.json"
        if not f.exists():
            saved=[]
            for h,q,h2,x,y in windows(rows):
                check()
                z=model(h,q,h2,x)
                assert np.isfinite(z).all()
                saved.append([i,y,*z])
            lane.write(f,dict(ordinal=i,model=weight,script=op,values=saved))
        a=lane.read(f)
        assert (a['ordinal'],a['model'],a['script'])==(i,weight,op)
        all_rows.extend(a['values'])
        pins.append(lane.pin(f))
        lane.write(root/"TP262-progress.json",dict(saved=i+1,total=len(sessions),windows=len(all_rows)))
    out=contrast(all_rows,"TP262-deli")
    return dict(eligible=out['eligible'],scored=out,source='DeliData',inventory=len(sessions),pins=hashlib.sha256(''.join(pins).encode()).hexdigest(),weight=weight,folds=5,draws=2000)
