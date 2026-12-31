"""Open local sequence classifier. No generation, no training, no demographic features."""
from pathlib import Path

import numpy as np
import word_table_lane as lane

REV="b95119ce93d3e065de6214e38cd4a97b0f2f2c6d"


class PairScores:
    def __init__(self,info,check):
        import torch
        from transformers import AutoTokenizer,AutoModelForSequenceClassification
        check()
        assert not torch.cuda.is_available()
        torch.set_num_threads(1)
        path=Path(info["root"])
        assert path.name==info["revision"]==REV and lane.pin(path/"PIN.json")==info["pin"]
        for name,pin in info["files"].items():
            check()
            assert lane.pin(path/name)==pin
        self.tok=AutoTokenizer.from_pretrained(path,local_files_only=True,trust_remote_code=False)
        self.model=AutoModelForSequenceClassification.from_pretrained(
            path,local_files_only=True,trust_remote_code=False,use_safetensors=True).eval()
        names=self.model.config.id2label
        assert [names[i].lower() for i in range(3)]==["contradiction","entailment","neutral"]
        self.check=check

    def __call__(self,left,right):
        import torch
        def windows(s):
            tokens=self.tok.encode(s,add_special_tokens=False)
            if not tokens:
                raise ValueError("No input tokens")
            return [tokens[i:i+250] for i in range(0,len(tokens),250)]
        a,b=windows(left),windows(right)
        result=[]
        for x,y in ((a,b),(b,a)):
            preds=[]
            for u in x:
                for v in y:
                    self.check()
                    # RoBERTa pair format uses two separating EOS tokens.
                    ids=[self.tok.bos_token_id,*u,self.tok.eos_token_id,self.tok.eos_token_id,*v,self.tok.eos_token_id]
                    assert len(ids)<=504
                    with torch.inference_mode():
                        score=self.model(input_ids=torch.tensor([ids])).logits[0].softmax(-1)
                    preds.append(score.numpy())
            result.extend(np.mean(preds,axis=0).tolist())
            result.append(float(max(q[0] for q in preds)))
        assert len(result)==8 and np.isfinite(result).all()
        return result


def compute(root,plan,unit,controls):
    from r46_features import batchwrite
    from r48_cpu import encode
    from r49_ask import audited
    assert unit=="TP286-bind"
    nli=PairScores(plan["nli"],controls.check)
    facts=[
        ("The bottle is empty.","The bottle is full."),
        ("The post office is closed.","The post office is closed."),
        ("The cyclist has stopped.","The tickets cost twelve dollars."),
    ]
    probabilities=[nli(a,b) for a,b in facts]
    direct=[int(np.argmax(v[:3])) for v in probabilities]
    tok=nli.tok
    first,second=facts[0]
    ids=tok(first,second)["input_ids"]
    assert ids==[tok.bos_token_id,*tok.encode(first,add_special_tokens=False),tok.eos_token_id,
                 tok.eos_token_id,*tok.encode(second,add_special_tokens=False),tok.eos_token_id]
    assert len(nli("bright "*315,"The sky is clear."))==8
    del nli
    rows,_=audited(root,plan,"Q109")
    data=[r["text"] for r in rows]
    assert len(data)==800
    meta,x,g=encode(root,"q109-openings",data,controls.check)
    f=root/"q109-openings.npz"
    if not f.exists():
        batchwrite(f,x=x,g=g)
    with np.load(f,allow_pickle=False) as z:
        assert np.array_equal(z["x"],x) and np.array_equal(z["g"],g)
    return dict(nli=plan["nli"]["pin"],eligible=direct==[0,1,2],directionalCheck=direct,
                controls=probabilities,tokenization=True,embeddings=meta,features=lane.pin(f),
                bank=plan["bank"]["pin"],labels=False)
