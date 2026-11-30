"""Durable batches of the fixed encoders. Q37s adds only the missing worry scalar."""

import os
import time

import numpy as np
import week_spark as fit
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_rosters import staged, stories

REG = "22e90646c03230dd8c00fe1cb98ff38149adc445467fd11c8050916ca8fcfbb9"
Q21 = "574e724abfdeafbe0ce067a495f21142cc0a557f9a560a1cf796ae816f1e8695"


def run(week, out, name, guard):
    from scipy.special import expit

    only_worry = name == "stories"
    if only_worry:
        full, parts, _, _ = stories(week)
        rows = full + parts
    else:
        rows = staged(week, name)
    require_pin(fit.ROOT / "registration.json", REG)
    pinned = lane.read(fit.ROOT / "registration.json")["models"]
    prefixes = ("worry/",) if only_worry else ("worry/", "need/", "base/")
    for key, h in pinned.items():
        if (
            key.startswith(prefixes)
            or key == "worry.npz"
            or (not only_worry and key in ("tags.npz", "channels.npz"))
        ):
            guard.check()
            require_pin(fit.MODELS / key, h)
    worry = fit.encoder("worry", 128)
    with np.load(fit.MODELS / "worry.npz", allow_pickle=False) as data:
        w, b = data["weights"], data["bias"]
    if not only_worry:
        q21 = fit.ROOT / "jobs/Q21"
        require_pin(q21 / "receipt.json", Q21)
        require_pin(
            q21 / "pride.npz", lane.read(q21 / "receipt.json")["outputs"]["pride.npz"]
        )
        with np.load(q21 / "pride.npz", allow_pickle=False) as d:
            pride = d["theta"].reshape(-1)
        with np.load(fit.MODELS / "tags.npz", allow_pickle=False) as d:
            tw, tb = d["weights"], d["bias"]
        base = fit.encoder("base", 128)
        need = fit.encoder("need", 128)
    start = time.monotonic()
    batch_dir = out / "batches"
    batch_dir.mkdir(exist_ok=True)
    files = {}
    for pos in range(0, len(rows), 100):
        guard.check()
        items = rows[pos : pos + 100]
        ids = np.array([r["id"] for r in items])
        path = batch_dir / f"from-{pos:06}.npz"
        if path.exists():
            with np.load(path, allow_pickle=False) as d:
                if (
                    not np.array_equal(d["id"], ids)
                    or not np.isfinite(d["worry"]).all()
                ):
                    raise ValueError("Saved frozen batch differs")
        else:
            texts = [r["text"] for r in items]
            arrays = {
                "id": ids,
                "worry": (worry(texts) @ w.T + b).reshape(len(items), -1),
            }
            if not only_worry:
                x = base(texts)
                need_x = need(texts)
                linear = need_x @ tw.T + tb
                arrays.update(
                    x=x,
                    needX=need_x,
                    tagLogits=linear,
                    tags=expit(linear),
                    ten=np.column_stack(
                        (fit.channels(x), expit(x @ pride[:-1] + pride[-1]))
                    ),
                )
            temp = path.with_suffix(".partial")
            if temp.exists():
                temp.rename(temp.with_suffix(".interrupted-" + str(time.time_ns())))
            fit.persist(temp, **arrays)
            os.replace(temp, path)
            if pos == 0:
                lane.write(
                    out / "first100.json",
                    {
                        "texts": len(items),
                        "seconds": time.monotonic() - start,
                        "projectedHours": (time.monotonic() - start)
                        * len(rows)
                        / len(items)
                        / 3600,
                    },
                )
        files[path.name] = lane.pin(path)
        lane.write(
            out / "progress.json",
            {"rows": pos + len(items), "total": len(rows), "at": lane.now()},
        )
    return {
        "rows": len(rows),
        "batches": files,
        "source": name,
        "registration": REG,
        "onlyWorry": only_worry,
        "storyRows": 2779 if only_worry else None,
    }
