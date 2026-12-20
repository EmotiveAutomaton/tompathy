"""Run from the workstation checkout with the existing week42 native verifier."""

import hashlib
import json
import sys
from pathlib import Path


def collect(n):
    from w39_dec19c import (
        CLOUDS,
        DEPTH,
        GAP,
        PIN,
        PUBLIC,
        RATE,
        REG,
        TIES,
        TURN_TRANSFER,
    )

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
    out = home / "dec19c" / f"{'B' if device == 'spark' else 'W'}{n}.json"
    if out.exists():
        z = json.loads(out.read_bytes())
    else:
        if device == "spark":
            if kind != "cpu":
                raise ValueError(
                    "Use the original GPU verifier for inherited Spark work"
                )
            names = [u["id"] for u in p["units"]]
            from w39_dec19c import B

            if not set(names) <= set(B):
                raise ValueError("Not an aggregate route")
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
    if kind == "cpu" and (
        n in (195, 197, 198, 200, 209, 210, 211, 212, 213, 214, 215)
        or set(z["results"])
        & (TIES.keys() | set(TURN_TRANSFER) | set(RATE + CLOUDS) | {GAP})
    ):
        from w39_dec19c_verify import audit

        report = out.parent / f"{n}-followup-check.json"
        inputs = json.loads((folder / f"{device}-code.json").read_bytes())
        if not report.exists():
            checks = audit(w, n, z, inputs, r.remote)
            with report.open("x") as f:
                json.dump(checks, f, allow_nan=False)
        checks = json.loads(report.read_bytes())
        assert checks["block"] == n and checks["released"] == z["exit"]["at"]
        assert {k: v["source"] for k, v in checks["results"].items()} == {
            k: v["pin"] for k, v in z["results"].items()
        }
    if not out.exists():
        with out.open("x") as f:
            json.dump(z, f, allow_nan=False)
    if kind == "gpu" and z["results"] and set(z["results"]) <= {"G77", "G78", *DEPTH}:
        import word_table_lane as lane

        evidence = {}
        for job, row in z["results"].items():
            index = w / "jobs" / job / "index.json"
            item = row["value"]
            assert lane.pin(index) == item["index"]
            entries = lane.read(index)
            assert (
                len(entries)
                == len({a[0] for a in entries})
                == item["fits"] + len(item["pilot"])
            )
            for prefix, metadata, blob in entries:
                assert Path(prefix).name == prefix
                path = index.parent / (prefix + ".json")
                assert (
                    lane.pin(path) == metadata
                    and lane.pin(path.with_suffix(".npz"))
                    == lane.read(path)["pin"]
                    == blob
                )
            evidence[job] = {"files": len(entries), "pin": item["index"]}
        report = out.parent / f"{n}-gpu-check.json"
        if report.exists():
            assert lane.read(report) == evidence
        else:
            with report.open("x") as f:
                json.dump(evidence, f)
