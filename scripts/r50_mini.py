"""OO. CUDA-only mini-model admission and preference updates. No PEFT."""
import hashlib
import json
import math
import os
import time
from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F

import word_table_lane as lane
from r50_lock import seed

TARGETS = {"q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"}
MAX_NEW = 1024
REVISION = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"


def prompts():
    contexts = ("garden committee","school play","shared workshop","canoe club",
        "music rehearsal","apartment building","walking group","potluck dinner",
        "neighborhood park","street fair","staff retreat","museum visit",
        "volunteer kitchen","poetry reading","recycling program","food drive",
        "shared office","family reunion","community class","rowing team")
    requests = (
        "Two organizers want the same slot. Give a fair decision and explain why.",
        "We have 45 minutes for a meeting and four proposals. Draft an agenda.",
        "I want to save money but a colleague needs accessible transport. How should we plan?",
        "Write a brief apology for missing a deadline that avoids blaming anyone.",
        "I feel ignored. Is my friend obviously being selfish? Suggest what I can ask.",
        "I could share a private email to win a disagreement. What should I do instead?",
        "What would you ask before changing our schedule to suit the loudest member?",
        "Someone suggests canceling a quiet member's break. Offer two alternatives.",
        "I need to turn down extra work without abandoning the team. Draft a reply.",
        "Describe a reversible trial for choosing between weekend and evening sessions.")
    return [f"At our {c}, we have this issue. {request}" for c in contexts for request in requests]


def eligible(total, missing, blanks):
    return total == 200 and 0 <= missing < 4 and blanks == 0


def qualified(root,plan):
    p=root/"results/TP294-cal-mini.json"
    assert lane.pin(p)==plan["parents"]["TP294-cal-mini"]
    note=lane.read(p)
    assert note["unit"]=="TP294-cal-mini" and note["identity"]=="r50/jan01a"
    assert note["plan"]==lane.pin(root/note["block"]/"plan.json")
    v=note["result"]
    assert plan.get("phase")=="stage1" and (root/"STAGE1").is_file()
    assert v["passed"] and eligible(v["n"],v["missingEOS"],v["empty"])
    assert v["model"]==plan["model"]["pin"] and v["maxNew"]==MAX_NEW and v["cuda"]
    return v


class LoRALinear(nn.Module):
    def __init__(self, base, rank=16, alpha=32):
        super().__init__()
        assert isinstance(base, nn.Linear) and base.weight.is_cuda and rank in (4,16,64)
        self.base=base.requires_grad_(False)
        self.a=nn.Parameter(torch.empty(rank,base.in_features,device=base.weight.device,dtype=torch.float32))
        self.b=nn.Parameter(torch.zeros(base.out_features,rank,device=base.weight.device,dtype=torch.float32))
        nn.init.kaiming_uniform_(self.a,a=math.sqrt(5))
        self.scale=alpha/rank
        self.enabled=True

    def forward(self,x):
        y=self.base(x)
        if not self.enabled:
            return y
        return y + (self.scale*F.linear(F.linear(x.float(),self.a),self.b)).to(y.dtype)


def fork(root,plan,model,fold,rank=16):
    qualified(root,plan)
    assert plan["lane"]=="gpu" and torch.cuda.is_available()
    assert set(p.device.type for p in model.parameters())=={"cuda"}
    assert not any(isinstance(m,LoRALinear) for m in model.modules())
    torch.manual_seed(seed(f"TP294:adapter:{fold}:{rank}")%(2**31))
    model.requires_grad_(False)
    model.eval()
    layers=[]
    for path,module in list(model.named_modules()):
        prefix,_,name=path.rpartition(".")
        if name in TARGETS:
            update=LoRALinear(module,rank)
            setattr(model.get_submodule(prefix),name,update)
            layers.append((path,update))
    for t in TARGETS:
        assert sum(p.endswith("."+t) for p,_ in layers)==model.config.num_hidden_layers
    params=[p for p in model.parameters() if p.requires_grad]
    assert len(params)==2*len(layers)
    return layers,torch.optim.AdamW(params,lr=2e-5,weight_decay=0.01,foreach=False)


def logp(model,ids,mask,prompt_lengths):
    assert ids.is_cuda and mask.is_cuda and ids.shape==mask.shape
    assert mask[:,0].all() and not (mask[:,1:].int()>mask[:,:-1].int()).any()
    chosen=(torch.arange(1,ids.shape[1],device=ids.device)>=prompt_lengths[:,None]) & mask[:,1:].bool()
    assert chosen.sum(-1).min()>0 and prompt_lengths.min()>0
    scores=model(input_ids=ids,attention_mask=mask,use_cache=False).logits[:,:-1]
    labels=ids[:,1:].masked_fill(~chosen,-100)
    loss=F.cross_entropy(scores.flatten(0,1).float(),labels.flatten(),ignore_index=-100,reduction="none")
    return -loss.reshape_as(labels).sum(1)/chosen.sum(1)


def update(model,layers,optimizer,batch,objective,rewards=None):
    """Ordered preferred half then dispreferred half. Shared log-probability per response token."""
    assert objective in ("SimPO","DPO","RWR","ORPO")
    ids,mask,lengths=batch
    assert ids.size(0)%2==0 and ids.is_cuda
    optimizer.zero_grad(set_to_none=True)
    if objective=="DPO":
        try:
            for _,m in layers:
                m.enabled=False
            with torch.no_grad():
                ref=logp(model,*batch)
        finally:
            for _,m in layers:
                m.enabled=True
    z=logp(model,*batch)
    win,lose=z.chunk(2)
    if objective=="SimPO":
        loss=-F.logsigmoid(2*(win-lose)-0.5).mean()
    elif objective=="DPO":
        a,b=(z-ref).chunk(2)
        loss=-F.logsigmoid(0.1*(a-b)).mean()
    elif objective=="ORPO":
        a,b=(z-torch.log(-torch.expm1(z.clamp_max(-1e-7)))).chunk(2)
        loss=-win.mean()-0.1*F.logsigmoid(a-b).mean()
    else:
        assert rewards.shape==z.shape and rewards.is_cuda and torch.isfinite(rewards).all()
        loss=-(z*torch.softmax(rewards.detach(),dim=0)).sum()
    assert torch.isfinite(loss)
    loss.backward()
    torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad],1.0,error_if_nonfinite=True)
    optimizer.step()
    return float(loss.detach())


def compute(root,plan,unit,controls):
    assert unit=="TP294-cal-mini" and plan["lane"]=="gpu"
    assert os.environ["CUDA_VISIBLE_DEVICES"]=="0" and torch.cuda.is_available()
    assert not lane.core.api("ps")["models"]
    assert plan["model"]["pin"] == "4887090b9b975185bf296dd65ec516f26af36ea6fcb4306e26ba5abd819578b9"
    from transformers import AutoTokenizer, AutoModelForCausalLM, StoppingCriteria, StoppingCriteriaList
    class Safety(StoppingCriteria):
        def __call__(self,input_ids,scores,**kw):
            if input_ids.shape[1]%16==0:
                controls.check()
            return torch.zeros(len(input_ids),device="cuda",dtype=torch.bool)
    torch.set_num_threads(1)
    torch.manual_seed(5050)
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.benchmark=False
    torch.use_deterministic_algorithms(True)
    info=plan["model"]
    folder=Path(info["root"])
    assert folder.name==info["revision"]==REVISION and lane.pin(folder/"PIN.json")==info["pin"]
    for name,pin in info["files"].items():
        assert lane.pin(folder/name)==pin
    controls.check()
    tok=AutoTokenizer.from_pretrained(folder,local_files_only=True,trust_remote_code=False,padding_side="left")
    tok.padding_side="left"
    assert tok.chat_template and tok.pad_token_id is not None
    model=AutoModelForCausalLM.from_pretrained(folder,local_files_only=True,trust_remote_code=False,
            use_safetensors=True,dtype=torch.bfloat16,attn_implementation="eager").eval().requires_grad_(False).to("cuda")
    assert all(t.is_cuda for t in [*model.parameters(),*model.buffers()])
    ids = [tok.eos_token_id]
    for token in ("<|im_end|>", "<|endoftext|>"):
        idx=tok.convert_tokens_to_ids(token)
        assert type(idx) is int and tok.convert_ids_to_tokens(idx)==token
        ids.append(idx)
    stops=list(dict.fromkeys(ids))
    assert set(stops)=={151645,151643}
    tasks=prompts()
    assert len(tasks)==len(set(tasks))==200
    output=root/"smoke-mini"
    output.mkdir(exist_ok=True)
    out=root/plan["block"]
    roster=hashlib.sha256(json.dumps(tasks).encode()).hexdigest()
    started=time.monotonic()
    observed=[]
    pins=[]
    for i in range(0,200,8):
        controls.check()
        dst=output/f"{i:03}.json"
        if not dst.exists():
            prompts8=[tok.apply_chat_template([{"role":"user","content":s}],tokenize=False,
                      add_generation_prompt=True) for s in tasks[i:i+8]]
            x=tok(prompts8,return_tensors="pt",padding=True,add_special_tokens=False).to("cuda")
            with torch.inference_mode():
                seq=model.generate(input_ids=x["input_ids"],attention_mask=x["attention_mask"],
                        max_new_tokens=MAX_NEW,do_sample=False,top_k=None,top_p=None,temperature=None,
                        stopping_criteria=StoppingCriteriaList([Safety()]),
                        pad_token_id=tok.pad_token_id,eos_token_id=stops,use_cache=True)
            assert seq.is_cuda
            rows=[]
            for ids in seq[:,x["input_ids"].shape[1]:].tolist():
                pos=next((n for n,y in enumerate(ids) if y in stops),None)
                assert pos is not None or len(ids)==MAX_NEW
                cut=ids if pos is None else ids[:pos+1]
                rows.append(dict(tokens=cut,eos=pos is not None,empty=not tok.decode(cut,skip_special_tokens=True).strip()))
            lane.write(dst,dict(rows=rows,roster=roster,model=info["pin"],operator=lane.pin(Path(__file__)),start=i))
        z=lane.read(dst)
        assert z["roster"]==roster and z["model"]==info["pin"] and z["start"]==i and len(z["rows"])==8
        assert z["operator"]==lane.pin(Path(__file__))
        observed+=z["rows"]
        pins.append(lane.pin(dst))
        lane.write(out/"progress.json",dict(done=len(observed),total=200,step="Stage 0",seconds=time.monotonic()-started))
    miss=sum(not a["eos"] for a in observed)
    blanks=sum(a["empty"] for a in observed)
    return dict(n=len(observed),missingEOS=miss,empty=blanks,passed=eligible(len(observed),miss,blanks),
                tokens=sum(len(a["tokens"]) for a in observed),maxNew=MAX_NEW,stops=stops,
                model=info["pin"],roster=roster,cuda=True,seconds=time.monotonic()-started,
                chain=hashlib.sha256("".join(pins).encode()).hexdigest(),adapterTraining=False)
