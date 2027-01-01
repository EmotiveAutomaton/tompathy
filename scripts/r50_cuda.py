"""GPU-only synthetic admission before any natural opening. One lease, exact unload."""
import hashlib
import json
import time
from contextlib import contextmanager

import word_table_lane as lane
from r50_lock import seed

OPTIONS = dict(num_ctx=8192, num_gpu=999, num_thread=1, temperature=0)


def hash_json(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True).encode()).hexdigest()


def resident(pin, role):
    lane.fit_or_wait(pin, role)
    row, = lane.core.api("ps")["models"]
    if row["digest"] != pin or row["size_vram"] < row["size"] or row["size"] <= 0:
        raise lane.Busy("Not entirely GPU-resident")
    return {k:row[k] for k in ("size", "size_vram", "digest")}


@contextmanager
def model(folder, guard, role, context=8192, *, budget=1024):
    assert context in (8192, 32768, 65536)
    options=dict(OPTIONS,num_ctx=context)
    assert role in ("A","B","C") and budget in (1024,1536)
    name,pin = {"A":lane.A, "B":lane.B, "C":("qwen3.5:122b","8b9d11d807c57feb1e2ecb0d6cbf40334c37dcc3523bed5540af4f927f112a37")}[role]
    assert name == ("qwen3.5:9b" if role=="A" else "qwen3.5:35b" if role=="B" else "qwen3.5:122b")
    limit = budget
    guard.check()
    lane.core.read_model(name, pin)
    if lane.core.api("ps")["models"]:
        raise lane.Busy("Foreign or stale model at handoff")
    owned = False
    try:
        # Loading an empty prompt cannot decode tokens. Require full residency before generation.
        val = lane.core.guarded_request("generate",dict(model=name, prompt="", stream=False,
            options=options, keep_alive="10m"),guard,600)
        owned = val.get("model") == name
        assert owned and val["done"] and not val.get("eval_count",0)
        info = resident(pin, role)
        lane.write(folder/f"admission-{role}.json",info)

        def call(label, system, prompt, budget, fmt=None, *, temperature=0):
            if budget != limit or temperature not in (0,.7) or "/" in label or "\\" in label or not label:
                raise ValueError("Unregistered generation or path")
            guard.check()
            # Qwen uses a byte-level vocabulary. Reserve 1,024 additional tokens for
            # role headers and chat formatting. Never allow automatic left clipping.
            if len((system+prompt).encode("utf-8"))+budget+1024>context:
                raise ValueError("Full context exceeds admission")
            q = dict(model=name, system=system, prompt=prompt, think=False, stream=False,
                     keep_alive="10m",options=dict(options,num_predict=budget,temperature=temperature,
                     seed=seed("reader:"+folder.parent.name+":"+folder.name+":"+label)%2147483647))
            if fmt: q["format"]=fmt
            p=folder/(label+".json")
            h=hash_json(q)
            if not p.exists():
                resident(pin, role)
                started=time.monotonic()
                val=lane.core.guarded_request("generate",q,guard,600)
                assert val["model"]==name and val["done"]
                resident(pin,role)
                lane.write(p,dict(request=h,model=pin,answer=val["response"],
                             reason=val.get("done_reason"), tokens=val.get("eval_count",0),
                             seconds=time.monotonic()-started))
            data=lane.read(p)
            assert data["request"]==h and data["model"]==pin
            return data
        yield call
    finally:
        if owned:
            now=lane.core.api("ps")["models"]
            if len(now)==1 and now[0]["digest"]==pin:
                lane.core.api("generate",dict(model=name,keep_alive=0))
            if lane.core.api("ps")["models"]:
                raise lane.Busy("Owned model release unconfirmed")
