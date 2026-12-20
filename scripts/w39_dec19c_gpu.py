"""December 19 limited W permits. The ordinary workstation reservation remains in force."""

import os
import sys
import time
from pathlib import Path

import rapid_gpu
import word_table_lane as lane
from w39_dec18b_gpu import device
from w39_dec19c import (
    DEPTH,
    DEVICE_BLOCKS,
    DEVICE_QUEUES,
    DRAIN,
    HOLD,
    PIN,
    REG,
    RUNTIME,
    authorize,
    check_device_order,
    cutoff,
    digest,
)
from w39_dec19c_states import extract
from w39_dec19c_states import inputs as state_inputs
from w39_lock import Park, check

SPECS = {
    **{n: set(range(180, 194)) for n in DEPTH},
    **{name: {number} for name, number in DEVICE_BLOCKS.items()},
    "G77": {177, 178, 179, 180, 181, 182},
    "G78": {177, 178, 179, 180, 181, 182, 183},
    "G75": {175, 176, 177},
    "G76": {175, 176, 177, 178, 179},
    "G73": {173, 174, 175},
    "G74": {173, 174, 175, 176, 177, 178},
}


def gpu_inputs(w, name):
    if name in ("G77", "G78") or name in DEPTH:
        from w39_dec19c_data import tap_files

        return [
            "workstation-gpu-hold.json",
            *[
                f"week42/dec18b/runtime/onnxruntime/capi/{s}"
                for s in (
                    "DirectML.dll",
                    "onnxruntime.dll",
                    "onnxruntime_pybind11_state.pyd",
                )
            ],
            *tap_files(w),
        ]
    return state_inputs(w, name)


def permit(w, block, q):
    if (
        q.get("campaignPin") != PIN
        or (w / "workstation-gpu-hold.json").is_file() is False
        or lane.pin(w / "workstation-gpu-hold.json") != HOLD
    ):
        raise ValueError("Newer reservation or unregistered campaign")
    jobs = [u["id"] for u in q["units"]]
    check_device_order(q["block"], jobs)
    if jobs not in (
        ["G73"],
        ["G74"],
        ["G73", "G74"],
        ["G75"],
        ["G76"],
        ["G75", "G76"],
        ["G77"],
        ["G78"],
        ["G77", "G78"],
        *([name] for name in DEPTH if name not in DEVICE_BLOCKS),
        *(list(seq) for seq in DEVICE_QUEUES.values()),
    ):
        raise ValueError("Unregistered device plan")
    for u in q["units"]:
        if not (w / "jobs" / u["id"] / "done.json").exists():
            check_one(w, block, q, u)


def check_one(w, block, q, u):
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
        or u["script"] != "scripts/w39_dec19c_gpu.py"
        or u["scriptPin"] != lane.pin(__file__)
        or u["cmd"]
        != [
            (w.parent / "readers-venv/Scripts/python.exe").as_posix(),
            "-B",
            u["script"],
            w.as_posix(),
            name,
        ]
        or u["needs_files"] != [w.as_posix() + "/" + p for p in gpu_inputs(w, name)]
        or lane.pin(w / "workstation-gpu-hold.json") != HOLD
        or (block / "runner-exit.json").exists()
        or (w / "jobs" / name / "done.json").exists()
    ):
        raise ValueError("Out of scope GPU permit")
    cutoff(True, u["maxSeconds"])


def main(w, name):
    block = Path(os.environ["W39_BLOCK_DIR"])
    u = authorize(w, block, name)
    q = lane.read(block.parent / "workstation_gpu.json")
    permit(w, block, q)
    check_one(w, block, q, u)
    assert lane.read(block.parent / "armed.json")["registeredCommit"] == REG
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
    runtime = (w / "week42/dec18b/runtime").resolve()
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
            if name in ("G77", "G78") or name in DEPTH:
                from w39_dec19c_dictionary import fit

                result = fit(w, out, safe, u)
            else:
                result = extract(w, out, safe, u)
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
    except Park:
        sys.exit(76)
    except (lane.Busy, lane.Pause):
        sys.exit(74)
