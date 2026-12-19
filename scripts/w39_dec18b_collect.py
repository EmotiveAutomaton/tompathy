"""Run from the workstation checkout with the existing week42 native verifier."""

import hashlib
import json
import sys
from pathlib import Path


def collect(n):
    from w39_dec18b import PIN, PUBLIC, REG

    w = Path(".local/week-20261129").resolve()
    home = w / "week42"
    sys.path.insert(0, str(home))
    from verify import ctx, r, source

    folder = Path(PUBLIC) / f"block-{n}"
    (plan,) = folder.glob("*-plan.json")
    p = json.loads(plan.read_bytes())
    label = p["lane"]
    if p["registration"] != REG or p["packetPin"] != PIN:
        raise ValueError("Packet mismatch")
    device, kind = label.split("_")
    if (
        hashlib.sha256((folder / f"{device}-code.json").read_bytes()).hexdigest()
        != p["codePin"]
    ):
        raise ValueError("Code inventory changed")
    if (
        hashlib.sha256((home / f"blocks/{n}/{label}.json").read_bytes()).hexdigest()
        != p["queuePin"]
    ):
        raise ValueError("Plan changed")
    out = home / "dec18b" / f"{'B' if device == 'spark' else 'W'}{n}.json"
    if out.exists():
        z = json.loads(out.read_bytes())
    else:
        if device == "spark":
            if kind != "cpu":
                raise ValueError(
                    "Use the original GPU verifier for inherited Spark work"
                )
            names = [u["id"] for u in p["units"]]
            # Only registered generated CPU aggregates may be returned from B.
            if not set(names) <= {
                "TP213-known",
                "TP217-regimes",
                "TP217-hidden",
                "TP217-hazard",
                "TP222-stop",
                "TP217-source",
                "TP218-anchor",
                "TP218-online",
                "TP218-shift",
                "TP222-optimizer",
                "TP216-made",
                "TP216-corner",
                "TP216-transfer",
                "TP216-replication",
                "TP216-interaction",
                "TP216-cost",
                "TP219-removal",
                "TP219-practice",
                "TP221-tasks",
                "TP221-transfer",
                "TP222-factorial",
                "TP222-expand",
                "TP222-power",
                "TP218-grid",
            }:
                raise ValueError("Unknown source")
            z = r.remote(
                source
                + f"""
n={int(n)}
s=inspect(w,'spark',n)['spark_cpu']
out={{}}
if s['released']:
    for name in {names!r}:
        if s['units'][name]['state']=='done':
            raw=(w/'cards'/name/'result.json').read_bytes()
            out[name]=dict(value=json.loads(raw),pin=hashlib.sha256(raw).hexdigest())
print(json.dumps(dict(state=s,results=out,exit=read(w/f'week42/blocks/{{n}}/spark_cpu/runner-exit.json') if s['released'] else None)))
"""
            )
        else:
            s = ctx["inspect"](w, "workstation", n)[label]
            z = {"state": s, "results": {}}
            if s["released"]:
                z["exit"] = json.loads(
                    (home / f"blocks/{n}/{label}/runner-exit.json").read_bytes()
                )
                if kind == "gpu":
                    import rapid_gpu

                    if not ctx["available"](
                        rapid_gpu.lock_path(w.parent / "rapid-20261127")
                    ):
                        raise ValueError("GPU lease still occupied")
                    z["gpuFreeAtVerification"] = True
                for name, saved in s["units"].items():
                    if saved["state"] != "done":
                        continue
                    file = w / (
                        f"cards/{name}/result.json"
                        if kind == "cpu"
                        else f"jobs/{name}/done.json"
                    )
                    data = file.read_bytes()
                    z["results"][name] = {
                        "pin": hashlib.sha256(data).hexdigest(),
                        "value": json.loads(data),
                    }
    state = z["state"]
    print(
        label,
        "native",
        state["native"],
        "release",
        state["released"],
        {k: v["state"] for k, v in state["units"].items()},
    )
    if not state["released"] or state["native"]:
        return
    assert z["exit"]["owner"] == state["dispatcher"]
    for u in p["units"]:
        name = u["id"]
        rec = state["units"][name]
        if rec["state"] != "done":
            continue
        assert rec["exit"] == 0 and not rec.get("workerNative") and rec["nativeExited"]
        if label == "workstation_cpu":
            assert rec["verifiedCountedRelease"]
        data = z["results"][name]
        assert data["value"]["packetPin"] == PIN and data["value"]["unit"] == name
        if device == "workstation":
            assert (
                hashlib.sha256((w / u["expected"]).read_bytes()).hexdigest()
                == data["pin"]
            )
            if kind == "gpu":
                assert not ctx["exact"](data["value"]["owner"]) and z.get(
                    "gpuFreeAtVerification"
                )
    if not out.exists():
        with out.open("x") as f:
            json.dump(z, f, allow_nan=False)
