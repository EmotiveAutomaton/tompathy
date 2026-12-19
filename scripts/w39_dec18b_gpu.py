"""Weekend B limited W permits. The ordinary workstation reservation remains in force."""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import rapid_gpu
import word_table_lane as lane
from w39_dec18b import CACHE, DRAIN, HOLD, PIN, RUNTIME, authorize, cutoff, digest
from w39_lock import Park, check

BASE = "../readers/models/minilm"
OTHER = "../readers/tp10-l3-a/seed-47"
HEADS = "../week-20261122/TP58-candidate-b/payload/models"
FROZEN = [
    "cards/TP215-bind/result.json",
    "cards/TP215-bind/menus.jsonl",
    "../../research/dec18b/cases.json",
    BASE + "/intake.json",
    OTHER + "/head.npz",
    "../readers/tp10-l3-a/receipt.json",
    "../readers/tp19-b/option-features.json",
    "workstation-gpu-hold.json",
]
SPECS = {"G68": {137, 138, 139}, "G69": {141, 142, 143}}
SPECS.update({"G70": {151, 152, 153}, "G71": {154, 155, 156}, "G72": {157, 158, 159}})


def inputs(w, job):
    if job not in SPECS:
        raise ValueError("Device permit not issued")
    if job in ("G70", "G71", "G72"):
        prev = {"G70": "G69", "G71": "G70", "G72": "G71"}[job]
        audits = [w / CACHE / f"W{i}.json" for i in sorted(SPECS[prev])]
        (audit,) = [p for p in audits if p.exists() and prev in lane.read(p)["results"]]
        release = lane.read(audit)
        done = f"jobs/{prev}/done.json"
        rec = lane.read(w / done)
        predictions = f"jobs/{prev}/predictions.npz"
        if not (
            release["state"]["released"]
            and not release["state"]["native"]
            and release["gpuFreeAtVerification"]
            and rec["unit"] == prev
            and rec["packetPin"] == PIN
            and lane.pin(w / done) == release["results"][prev]["pin"]
            and lane.pin(w / predictions) == rec["forecastPin"]
        ):
            raise ValueError("Predecessor verification failed")
        paths = inputs(w, prev) + [audit.relative_to(w).as_posix(), done, predictions]
        if job == "G70":
            paths.append("../../docs/exchange/r42/dec18b/SECOND_BLOCK.md")
        return paths
    if job == "G69":
        rec = lane.read(w / "jobs/G68/done.json")
        candidates = [w / CACHE / f"W{n}.json" for n in sorted(SPECS["G68"])]
        matches = [
            a for a in candidates if a.exists() and "G68" in lane.read(a)["results"]
        ]
        if len(matches) != 1:
            raise ValueError("Missing unique verified G68 predecessor")
        verified = lane.read(matches[0])
        if not (
            verified["state"]["released"]
            and not verified["state"]["native"]
            and verified["gpuFreeAtVerification"]
            and rec["packetPin"] == PIN
            and lane.pin(w / "jobs/G68/done.json") == verified["results"]["G68"]["pin"]
        ):
            raise ValueError("G68 release or receipt mismatch")
        return (
            FROZEN[:3]
            + [
                matches[0].relative_to(w).as_posix(),
                "jobs/G68/done.json",
                "workstation-gpu-hold.json",
            ]
            + [
                CACHE + "/runtime/onnxruntime/capi/" + k
                for k in (
                    "DirectML.dll",
                    "onnxruntime.dll",
                    "onnxruntime_pybind11_state.pyd",
                )
            ]
        )
    return (
        FROZEN
        + [
            path + "/" + f
            for path in (BASE, OTHER + "/encoder")
            for f in ("config.json", "tokenizer.json", "model.safetensors")
        ]
        + [HEADS + "/" + k + ".npz" for k in ["tags", "channels", "pride"]]
        + [
            CACHE + "/runtime/onnxruntime/capi/" + k
            for k in [
                "DirectML.dll",
                "onnxruntime.dll",
                "onnxruntime_pybind11_state.pyd",
            ]
        ]
    )


def permit(w, block, q):
    (u,) = q["units"]
    name = u["id"]
    if (
        os.name != "nt"
        or q["lane"] != "workstation_gpu"
        or q["block"] not in SPECS.get(name, set())
        or block.resolve()
        != (w / f"week42/blocks/{q['block']}/workstation_gpu").resolve()
        or u["packetPin"] != PIN
        or u["park"] != DRAIN
        or u["maxSeconds"] != RUNTIME[name]
        or u["script"] != "scripts/w39_dec18b_gpu.py"
        or u["scriptPin"] != lane.pin(__file__)
        or u["cmd"]
        != [
            (w.parent / "readers-venv/Scripts/python.exe").as_posix(),
            "-B",
            u["script"],
            w.as_posix(),
            name,
        ]
        or u["needs_files"] != [w.as_posix() + "/" + p for p in inputs(w, name)]
        or lane.pin(w / "workstation-gpu-hold.json") != HOLD
        or (block / "runner-exit.json").exists()
        or (w / "jobs" / name / "done.json").exists()
    ):
        raise ValueError("Out of scope GPU permit")
    cutoff(True, u["maxSeconds"])


def menu_texts(w):
    from w39_dec18b_editor import cases

    a = w / "cards/TP215-bind"
    assert lane.read(a / "result.json")["menusPin"] == lane.pin(a / "menus.jsonl")
    result = set()
    for line in (a / "menus.jsonl").read_bytes().splitlines():
        r = json.loads(line)
        if len(r["menu"]) == 5:
            result.update(r["menu"])
            result.add(r["prefix"])
    editor = lane.read(w.parents[1] / "research/dec18b/cases.json")
    assert editor == cases()
    for r in editor:
        result.add(r["draft"])
        result.update(m["text"] for m in r["menu"])
    return sorted(result)


def device():
    raw = subprocess.check_output(
        [
            "nvidia-smi",
            "--query-gpu=name,memory.free,memory.total,temperature.gpu,utilization.gpu",
            "--format=csv,noheader,nounits",
        ],
        text=True,
        timeout=10,
    )
    name, free, total, temp, util = [s.strip() for s in raw.strip().split(",")]
    if name != "NVIDIA GeForce RTX 4070 SUPER":
        raise ValueError("Wrong adapter")
    return {
        "free": int(free),
        "total": int(total),
        "temp": float(temp),
        "util": int(util),
    }


def project(w, kind):
    import numpy as np
    from rapid_gpu import require_pin
    from scipy.special import expit, softmax

    if kind == "base":
        from rapid_content import CHANNEL
        from w39_week42_topup_isear import original_heads

        base, _, weights, bias, theta = original_heads(w)
        require_pin(w / HEADS / "channels.npz", CHANNEL)
        with np.load(w / HEADS / "channels.npz", allow_pickle=False) as opened:
            h = dict(opened)
        p = h["parameters"]

        def scores(x):
            ch = np.tile(h["constants"], (len(x), 1))
            ch[:, h["active"]] = expit(x.astype(float) @ p[:-1] + p[-1])
            return np.column_stack(
                [x, expit(x @ weights.T + bias), ch, expit(x @ theta[:-1] + theta[-1])]
            ).astype("f4")

        return base, scores
    receipt = lane.read(w / "../readers/tp10-l3-a/receipt.json")
    saved = lane.read(w / "../readers/tp19-b/option-features.json")
    assert receipt["selected_seed"] == saved["reader"]["selectedSeed"] == 47
    for f, pin in receipt["rows"]["47"]["files"].items():
        require_pin(w / OTHER / f, pin)
    require_pin(w / OTHER / "head.npz", saved["reader"]["headPin"])
    with np.load(w / OTHER / "head.npz", allow_pickle=False) as opened:
        h = dict(opened)
    indices = [int(a.split("_")[1]) for a in saved["names"] if a.startswith("rated_")]
    assert len(indices) == 8

    def scores(x):
        return np.column_stack(
            [
                softmax(x @ h["weights"].T + h["bias"], axis=1),
                (x @ h["ratings_weights"].T + h["ratings_bias"])[:, indices],
            ]
        ).astype("f4")

    return w / OTHER / "encoder", scores


def intact(stem, key):
    path = stem.with_suffix(".npy")
    rec = stem.with_suffix(".json")
    if not rec.is_file():
        return False
    a = lane.read(rec)
    if a["key"] != key or not path.exists() or lane.pin(path) != a["pin"]:
        raise ValueError("Changed shard")
    return True


def frozen(w, out, safe, unit):
    import gc

    import numpy as np
    from w39_dec18b_dml import BATCH, Frozen, adapter

    index = adapter()
    texts = menu_texts(w)
    source = digest(texts)
    binding = digest(
        [
            unit["inputPins"],
            lane.pin(__file__),
            lane.pin(Path(__file__).with_name("w39_dec18b_dml.py")),
            source,
        ]
    )
    result = {}
    for kind, width in [("base", 413), ("option", 21)]:
        safe()
        path, score = project(w, kind)
        encoder = Frozen(path, index, out)
        pilot = encoder.pilot(path)
        safe()
        folder = out / kind
        folder.mkdir(exist_ok=True)
        receipts = []
        reused = 0
        truncated = 0
        for i in range(0, len(texts), 512):
            safe()
            part = texts[i : i + 512]
            stem = folder / f"{i:06}"
            key = digest([binding, kind, i, part])
            if not intact(stem, key):
                tick = time.monotonic()
                vectors = []
                lost = 0
                for j in range(0, len(part), BATCH):
                    safe()
                    x, trim = encoder.encode(part[j : j + BATCH])
                    vectors.append(score(x))
                    lost += trim
                a = np.concatenate(vectors)
                if a.shape != (len(part), width) or not np.isfinite(a).all():
                    raise ValueError("Invalid features")
                tmp = stem.with_suffix(".partial")
                with tmp.open("wb") as f:
                    np.save(f, a, allow_pickle=False)
                os.replace(tmp, stem.with_suffix(".npy"))
                lane.write(
                    stem.with_suffix(".json"),
                    {
                        "key": key,
                        "pin": lane.pin(stem.with_suffix(".npy")),
                        "rows": len(a),
                        "truncated": lost,
                        "seconds": time.monotonic() - tick,
                    },
                )
            else:
                reused += len(part)
            rec = lane.read(stem.with_suffix(".json"))
            receipts.append(rec["pin"])
            truncated += rec["truncated"]
            lane.write(
                out / "progress.json",
                {
                    "at": lane.now(),
                    "kind": kind,
                    "rows": len(result) * len(texts) + i + len(part),
                    "total": 2 * len(texts),
                    "valid": i + len(part),
                },
            )
        result[kind] = {
            "pilot": pilot,
            "parts": receipts,
            "reused": reused,
            "truncated": truncated,
            "width": width,
        }
        del encoder
        gc.collect()
    return {
        "features": result,
        "unique": len(texts),
        "source": source,
        "binding": binding,
        "batch": BATCH,
        "tokenCap": 128,
    }


def main(w, name):
    block = Path(os.environ["W39_BLOCK_DIR"])
    u = authorize(w, block, name)
    q = lane.read(block.parent / "workstation_gpu.json")
    permit(w, block, q)
    out = w / "jobs" / name
    out.mkdir(exist_ok=True, parents=True)
    old = w.parent / "rapid-20261127"
    rapid_gpu.END = DRAIN
    check(w, block)
    rapid_gpu.check_stop(old)
    import psutil
    from tompathy_engine.eval.back_half.resources import guard

    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    os.environ.update(
        TOKENIZERS_PARALLELISM="false",
        HF_HUB_OFFLINE="1",
        TRANSFORMERS_OFFLINE="1",
        USE_TF="0",
    )
    runtime = (w / CACHE / "runtime").resolve()
    sys.path.insert(0, str(runtime))
    with lane.lease(rapid_gpu.lock_path(old)):
        cold = device()
        if (
            cold["free"] < 3072
            or cold["util"] >= 35
            or cold["temp"] >= 75
            or min(guard().values()) < 14
            or lane.core.api("ps")["models"]
        ):
            lane.write(
                out / "wait.json",
                {
                    "at": lane.now(),
                    "device": cold,
                    "reason": "shared workstation admission",
                },
            )
            return 74
        owner = dict(
            **lane.identity(), at=lane.now(), job=name, script=lane.pin(__file__)
        )
        lane.write(out / "owner.json", owner)
        start = time.monotonic()
        deadline = start + u["maxSeconds"]
        last = 0
        low = cold["free"]
        with lane.core.Guard(out, 0, deadline=deadline) as thermal:

            def safe():
                nonlocal last, low
                check(w, block)
                cutoff(False)
                rapid_gpu.check_stop(old)
                lane.Checks(w, out, thermal).check()
                if lane.pin(w / "workstation-gpu-hold.json") != HOLD:
                    raise Park("Changed reservation")
                if time.monotonic() - last > 5:
                    last = time.monotonic()
                    guard()
                    low = min(low, device()["free"])
                    if low < 1024:
                        raise lane.Pause("Reserve")

            safe()
            if name == "G68":
                result = frozen(w, out, safe, u)
            elif name == "G69":
                from w39_dec18b_rank import gpu_menu

                result = gpu_menu(w, out, safe)
            elif name in ("G70", "G71", "G72"):
                from w39_dec18b_follow import measure

                result = measure(w, out, safe, name)
            else:
                raise ValueError(name)
            safe()
        lane.write(
            out / "done.json",
            dict(
                **result,
                unit=name,
                owner=owner,
                seconds=time.monotonic() - start,
                packetPin=PIN,
                planPin=digest(u),
                ended=lane.now(),
                startFreeMiB=cold["free"],
                minObservedFreeMiB=low,
            ),
        )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(Path(sys.argv[1]), sys.argv[2]))
    except (lane.Busy, lane.Pause):
        sys.exit(74)
