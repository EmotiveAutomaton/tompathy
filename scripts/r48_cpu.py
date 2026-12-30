"""Spark inference inputs. Only pinned small frozen encoders use the CPU."""
import numpy as np
import r46_features as features
import r46_natural as natural
import r47_prism as prism
import word_table_lane as lane
from r48_open import bank


def encode(root, name, strings, check, cache=None, heads=None, pins=None):
    w=root.parents[1]/"week-20261129"
    part=root/"glass"/name
    part.mkdir(parents=True,exist_ok=True)
    panel=sorted(dict.fromkeys(strings),key=len)
    cache={} if cache is None else cache
    heads={} if heads is None else heads
    saved={s:cache[s] for s in panel if s in cache}
    full={s:heads[s] for s in panel if s in heads}
    _,meta=natural.encode_pairs(w,root,part,name,[(s,s) for s in panel],check,(saved,pins or {}))
    check()
    if len(full)<len(panel):
        extra,h=prism.complete(w,root,part,panel,full,check,audit=False,panel=name)
    else:
        dest=part/"readings.npz"
        if not dest.exists():
            features.batchwrite(dest,glass=np.stack([full[k] for k in panel]),fresh=np.array([],dtype=int))
        h=lane.pin(dest)
    loc={s:i for i,s in enumerate(panel)}
    ix=np.array([loc[t] for t in strings])
    with np.load(part/"readings.npz",allow_pickle=False) as g, np.load(part/"inputs.npz",allow_pickle=False) as z:
        assert g['glass'].shape==(len(panel),38) and z['base'].shape==(len(panel),384)
        assert np.isfinite(g['glass']).all() and np.isfinite(z['base']).all()
        return dict(base=meta["inputs"],glass=h,rows=len(ix),distinct=len(panel),
                    cachedBase=len(saved),cachedGlass=len(full)),z['base'][ix],g['glass'][ix]


def prompts(root, plan, check):
    control=lane.read(root/"dec29a-b02/components/TP281-cal.json")["result"]
    data=[]
    hashes=[]
    for u in ("107","108"):
        info=control["bank"]["rosters"][u]
        f=root/f"Q{u}-openings.json"
        assert info["matched"] and lane.pin(f)==info["files"][0]
        hashes.append(lane.pin(f))
        data.extend(r["text"] for r in lane.read(f))
    assert len(data)==1200
    meta,x,g=encode(root,"openings",data,check)
    dst=root/"opening-features.npz"
    if not dst.exists():features.batchwrite(dst,x=x,g=g)
    with np.load(dst,allow_pickle=False) as a:
        assert np.array_equal(x,a['x']) and np.array_equal(g,a['g'])
    return dict(meta,openings=hashes,features=lane.pin(dst))


def run(root,plan,unit,check):
    if plan["step"]=="openings":
        return prompts(root,plan,check)
    raise ValueError(unit)
