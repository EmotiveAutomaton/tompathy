"""Workstation, one counted process. Never acquires the workstation GPU."""

import os
import runpy
import shutil
import sys
import time
from pathlib import Path

import r46_lock as lock
import word_table_lane as lane
from tompathy_engine.eval.back_half.resources import benchmark_priority, guard


def compute(w, root, name, check):
    import r46_units

    return r46_units.compute(w, root, name, check)


def run(block, units):
    # Windows strips empty variables from a child environment.
    os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
    benchmark_priority(1)
    w = Path(".local/week-20261129").resolve()
    root = w.parent / lock.IDENTITY
    sl = Path("../SoundingLine/sounding-line").resolve()
    out = root / block
    assert block.startswith("dec26a-w") and units and os.name == "nt"
    lock.check(root, block, [w])
    out.mkdir()
    (root / "results").mkdir(exist_ok=True)
    plan = {
        "identity": lock.IDENTITY,
        "block": block,
        "units": units,
        "owner": lane.identity(),
        "packet": lock.PACKET,
        "scripts": {
            p.name: lane.pin(p)
            for p in [
                *Path(__file__).parent.glob("r46_*.py"),
                Path("engine/tompathy_engine/serve/r45_voice.py"),
                Path("scripts/engine-two-day-job.py"),
                Path("scripts/word_table_lane.py"),
                Path("scripts/spark-reader-job.py"),
                *Path("scripts").glob("r45_*.py"),
                Path("scripts/r43_w.py"),
                Path("scripts/r43_lock.py"),
                Path("scripts/r43_tempo.py"),
                Path("scripts/r44_workstation.py"),
                Path("scripts/r44_lock.py"),
                Path("scripts/w39_dec19c_contracts.py"),
            ]
        },
    }
    assert len(set(units)) == len(units)
    if units == ["TP271-ext-training"]:
        plan["training"] = lane.read(root / (block + "-training.json"))
    if "TP271-atlas" in units:
        assert units == ["TP271-atlas"]
        plan["atlas"] = lane.pin(root / "tp271-atlas-plan.json")
    if "TP273-emogator-wavlm" in units:
        assert units == ["TP273-emogator-wavlm"]
        plan["vocal"] = {
            "source": lane.pin(root / "tp273-plan.json"),
            "rules": lane.pin(Path("docs/exchange/r46/dec26a/VOCAL_EXTENSION.md")),
        }
    if "TP271-anchors" in units:
        plan["parts"] = {"TP271-anchors": "casino-opening-D3-v1"}
        assert not any(root.glob("dec26a-w*/components/TP271-anchors.json"))
    if "TP274-r48-external-bench" in units:
        assert units == ["TP274-r48-external-bench"]
        plan["parts"] = {units[0]: "local-next-turn-v1"}
        plan["turns"] = lane.pin(root / "tp274-turns.json")
        assert not any(root.glob("dec26a-w*/components/TP274-r48-external-bench.json"))
    for name in units:
        assert name in lane.read(root / "registration.json")["units"] or (
            name == "TP271-ext-training" and "training" in plan
        )
        assert not (root / "results" / (name + ".json")).exists()
    snap = out / "snapshot"
    snap.mkdir()
    for f, h in plan["scripts"].items():
        source = (
            Path("engine/tompathy_engine/serve" if f == "r45_voice.py" else "scripts")
            / f
        )
        shutil.copyfile(source, snap / f)
        assert lane.pin(snap / f) == h
    sys.path.insert(0, str(snap))
    lane.write(out / "plan.json", plan)
    lease = runpy.run_path(str(snap / "engine-two-day-job.py"))["lease"]

    def check():
        lock.check(
            root, block, [w, w / "week42", w.parent / "bench", w.parent / "word-table"]
        )
        guard()

    large_units = (
        "TP270-extract",
        "TP271-wiki",
        "TP271-multi",
        "TP271-private",
        "TP271-anchors",
        "TP270-atlas",
        "TP271-atlas",
        "TP272-latency",
        "TP273-emogator-wavlm",
        "TP274-r48-external-bench",
    )
    with lease(
        sl,
        out,
        large=any(n.startswith(large_units) for n in units),
        card="ToMpathy-" + block,
    ):
        for name in units:
            check()
            dest = root / "results" / (name + ".json")
            if name in plan.get("parts", {}):
                dest = out / "components" / (name + ".json")
                dest.parent.mkdir(exist_ok=True)
            assert not dest.exists()
            t = time.time()
            lane.write(out / "active.json", {"unit": name, "started": t})
            try:
                if name == "TP274-r48-external-bench":
                    import r46_multiparty as turns

                    assert name == turns.UNIT and plan["parts"][name] == turns.PART
                    assert plan["turns"] == lane.pin(root / "tp274-turns.json")
                    result = turns.component(w, root, check)
                    assert result["component"] == turns.PART and result["localOnly"]
                    assert not result["eligible"] and not result["primary"]
                elif name in plan.get("parts", {}):
                    import r46_anchor

                    assert name == r46_anchor.UNIT
                    assert plan["parts"][name] == r46_anchor.PART
                    result = r46_anchor.component(w, root, check)
                    assert result["component"] == plan["parts"][name]
                    assert not result["eligible"] and not result["primary"]
                elif name == "TP271-ext-training":
                    import r46_training

                    result = r46_training.run(root, check)
                else:
                    result = compute(w, root, name, check)
            except Exception as exc:
                lane.write(
                    out / "failed.json", {"unit": name, "error": type(exc).__name__}
                )
                raise
            check()
            lane.write(
                dest,
                {
                    "identity": lock.IDENTITY,
                    "block": block,
                    "owner": plan["owner"],
                    "plan": lane.pin(out / "plan.json"),
                    "unit": name,
                    "started": t,
                    "ended": time.time(),
                    "result": result,
                },
            )
            print(name, "durable", flush=True)
        lane.write(out / "done.json", {"owner": plan["owner"], "ended": time.time()})


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2:])
