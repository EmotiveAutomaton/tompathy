"""TP131 and TP132 on TP123's recalled-event contrast, using the same held source."""

from collections import Counter
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from w39_anxiety_loss import agreed, outside_tags, standardized
from w39_carry import load
from w39_key_events import arm_inputs, intercept
from w39_leg40 import write
from w39_leg40_matrix_shuffles import writer_blocks, shuffled_order


def measure(week, name, check):
    import op_cell_contrast as op

    base = week / "leg40/verified/block-06/TP123-timing.json"
    parent = lane.read(base)
    if parent["operatorPin"] != lane.pin(Path(op.__file__)):
        raise ValueError("Timing contrast operator differs")
    out = week / "cards" / name
    folder, meta = load(week)
    labels = meta["panels"]["envent"]["channels"]
    timing = lane.read(week / "copies/key-timing.json")
    file = week / "copies" / timing["file"]
    require_pin(file, timing["pin"])
    with np.load(file, allow_pickle=False) as src:
        if not np.array_equal(src["enventIds"], np.load(folder / "envent-ids.npy", allow_pickle=False)):
            raise ValueError("Original timing roster differs")
        b, w = src["enventTiming"].T
    with np.load(folder / "envent-mark.npz", allow_pickle=False) as src:
        x, raw, tags, score, writers, mark = (src[k] for k in ("x","channels","tags","scores","writer","mark"))
    common = agreed(b,w)
    key = arm_inputs(common,mark)
    eligible = (key["need"] >= 0) & (key["direction"] >= 0)
    strata = np.unique(np.column_stack((key["need"],key["direction"],np.zeros(len(x),int))),
                       axis=0,return_inverse=True)[1].reshape(-1)
    for weight, prob in zip(raw,score.T,strict=True):
        intercept(x, weight, prob)
    adjusted = outside_tags(raw,tags)
    parent_rows = parent["tables"]["recall"]
    shuffle = name == "TP132-recall-timing"
    groups = writer_blocks(writers)
    identity = np.arange(len(x))
    rows = {}
    variants = (("shuffle",common,adjusted),) if shuffle else (("reader-B",b,adjusted),("reader-W",w,adjusted),("tags-kept",common,raw))
    for variant, when, weights in variants:
        y = standardized(x @ weights.T)
        rotations = []
        for j in range(200):
            if j % 20 == 0:
                check()
            rotations.append(heads(weights,"TP123","rot",j))
        a, landed = eligible & (when==1), eligible & (when==2)
        if np.array_equal(when, common) and (int(a.sum()),int(landed.sum())) != (parent["counts"]["recall"]["ahead"],parent["counts"]["recall"]["landed"]):
            raise ValueError("Agreed timing counts differ from parent")
        for col,ch in enumerate(labels):
            old = parent_rows[ch]
            if shuffle and old["call"] != "met":
                continue
            null = standardized(x @ np.stack(rotations)[:,col,:].T).T
            def estimate(order):
                return op.run(y[order,col],a,landed,strata,writers,y_rot=null[:,order],B=2000,seed=23)
            if shuffle:
                # Same unpermuted observations must reproduce the original call and its band.
                control = estimate(identity)
                if not all(np.isclose(control[k],old["result"][k],atol=1e-8) for k in ("strat","strat_lo","strat_hi","band_lo","band_hi")):
                    raise ValueError("Original event contrast or band differs")
                counts = Counter()
                moved = []
                for i in range(200):
                    check()
                    dest = out / "draws" / ch / f"{i:03}.json"
                    order = shuffled_order(groups,len(x),[23,132,123,i])
                    if not dest.is_file():
                        result = estimate(order)
                        write(dest,{"draw":i,"word":op.verdict(result,"higher")["word"],"parent":lane.pin(base)})
                    cell = lane.read(dest)
                    if cell["draw"]!=i or cell["parent"]!=lane.pin(base):
                        raise ValueError("Wrong saved shuffle")
                    counts[cell["word"]]+=1
                    moved.append(int((order!=identity).sum()))
                    write(out/"progress.json",{"channel":ch,"completeShuffles":i+1,"totalShuffles":200})
                rows[ch]={"counts":dict(counts),"movedRange":[min(moved),max(moved)],"original":old["call"]}
            else:
                check()
                result = estimate(identity)
                rows[f"{variant}/{ch}"]={"original":old["call"],"variant":op.verdict(result,"higher")["word"],"result":result}
    write(out/"result.json", {"card":name,"rows":rows,"parentPin":lane.pin(base),"operatorPin":parent["operatorPin"],
                              "sourceRows":len(x),"writers":len(np.unique(writers)),
                              "limit":"One recalled-event source. Need and direction strata use reader B. These checks do not measure the live-versus-recall difference."})
    return 0
