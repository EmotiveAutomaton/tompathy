"""Registered Round 39 units under the installed GPU lease and thermal/memory guards."""

import contextlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import rapid_gpu as gpu
import word_table_lane as lane
from w39_lock import END, Park, SafetyStop, check
from w39_questions import FIELDS
from w39_rate import arm
from w39_rosters import blogs, changed_g13, copied, pilot, select, staged


def aggregate(out, items, sets):
    source = {k: (out / k / "rows.jsonl").open(encoding="utf8") for k in sets}
    dst = out / "rows.jsonl"
    try:
        tmp = dst.with_suffix(".partial")
        with tmp.open("w", encoding="utf8") as f:
            for i, item in enumerate(items):
                values = {}
                for key, stream in source.items():
                    row = json.loads(stream.readline())
                    if row["id"] != item["id"] or row["index"] != i:
                        raise ValueError("Final row binding differs")
                    values[key] = row["values"]
                f.write(json.dumps({"id": item["id"], "values": values}) + "\n")
            if any(f.read(1) for f in source.values()):
                raise ValueError("Extra final row")
        os.replace(tmp, dst)
    finally:
        for f in source.values():
            f.close()
    return {"rows": len(items), "rowsPin": lane.pin(dst), "arms": sets}


def embeds(out, guard):
    import numpy as np

    defs = Path(__file__).with_name("w39_definitions.json")
    definitions = lane.read(defs)
    model, h = lane.B
    lane.core.read_model(model, h)
    path = out / "embeddings"
    path.mkdir(exist_ok=True)
    if lane.core.api("ps")["models"]:
        raise lane.Busy("Resident before embeddings")
    owned = False
    try:
        for label, definition in definitions["definitions"].items():
            file = path / (label + ".json")
            if file.exists():
                row = lane.read(file)
                if row["definitionPin"] != lane.pin(defs) or row["modelPin"] != h:
                    raise ValueError("Changed saved definition embedding")
                continue
            guard.check()
            owned = True
            raw = lane.core.api(
                "embed",
                {
                    "model": model,
                    "input": definition["text"],
                    "truncate": False,
                    "keep_alive": "10m",
                    "options": {"num_thread": 3},
                },
                timeout=120,
            )
            lane.fit_or_wait(h, "B")
            vec = np.asarray(raw["embeddings"], float)
            if (
                vec.ndim != 2
                or vec.shape[0] != 1
                or vec.shape[1] < 2
                or not np.isfinite(vec).all()
            ):
                raise ValueError("Invalid definition embedding")
            lane.write(
                file,
                {
                    "modelPin": h,
                    "definitionPin": lane.pin(defs),
                    "vector": vec[0].tolist(),
                },
            )
    finally:
        if owned and any(r["digest"] == h for r in lane.core.api("ps")["models"]):
            lane.core.api("generate", {"model": model, "keep_alive": 0})
    import week_spark as fit
    from w39_frozen import REG

    gpu.require_pin(fit.ROOT / "registration.json", REG)
    pins = lane.read(fit.ROOT / "registration.json")["models"]
    for key, digest in pins.items():
        if key.startswith("base/"):
            guard.check()
            gpu.require_pin(fit.MODELS / key, digest)
    file = path / "base-vectors.json"
    if file.is_file():
        stored = lane.read(file)
        if stored["registration"] != REG or stored["definitionPin"] != lane.pin(defs):
            raise ValueError("Saved base embedding binding differs")
    else:
        guard.check()
        labels = list(definitions["definitions"])
        vectors = fit.encoder("base", 128)(
            [definitions["definitions"][v]["text"] for v in labels]
        )
        if vectors.shape != (29, 384) or not np.isfinite(vectors).all():
            raise ValueError("Invalid registered base vectors")
        lane.write(
            file,
            {
                "registration": REG,
                "definitionPin": lane.pin(defs),
                "labels": labels,
                "vectors": vectors.tolist(),
            },
        )
    lane.write(
        out / "definitions-done.json",
        {
            "definitionPin": lane.pin(defs),
            "files": {p.name: lane.pin(p) for p in path.glob("*.json")},
        },
    )
    return {f.name: lane.pin(f) for f in path.glob("*.json")}


def cold_start_ready(block, job):
    """Protect the last G59/G60 load attempts after the block 100 server stalls."""
    if job not in ("G59", "G60", "G66", "G67") or block.name != "workstation_gpu":
        return True
    # 7,116 MiB free without the reader and 353 MiB during the failed load.
    # Keep one GiB free over that observed difference during cold start.
    required = (7116 - 353) + 1024
    sample = subprocess.check_output(
        ["nvidia-smi", "--id=0", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
        text=True, timeout=15,
    )
    free = int(sample.strip())
    lane.write(block / (job + "-cold-start.json"), dict(
        at=lane.now(), job=job, freeMiB=free, requiredMiB=required, admitted=free >= required
    ))
    return free >= required


def run(week, job, name):
    if os.name == "nt" and (week / "workstation-gpu-hold.json").exists():
        from w39_week42_r45_permit import released
        if not released(week,Path(os.environ["W39_BLOCK_DIR"]),job):
            raise Park("Workstation GPU reserved for the owner")
    gpu.END = END
    if gpu.END != END:
        raise RuntimeError("Wrong inherited cutoff")
    check(week)
    lane.settings()
    block = Path(os.environ["W39_BLOCK_DIR"])
    out = week / "jobs" / ("G13r-resume" if job == "G13r" else job)
    if name:
        out = out / name
    out.mkdir(exist_ok=True, parents=True)
    old = week.parent / "rapid-20261127"
    with lane.lease(gpu.lock_path(old)):
        gpu.check_stop(old)
        if lane.core.api("ps")["models"]:
            return 74
        if not cold_start_ready(block, job):
            return 74
        lane.write(
            out / "owner.json",
            {
                **lane.identity(),
                "at": lane.now(),
                "job": job,
                "script": lane.pin(__file__),
            },
        )
        with lane.core.Guard(
            out, 0, deadline=time.monotonic() + END - time.time()
        ) as thermal:

            class Guard:
                def check(self):
                    check(week, block)
                    gpu.check_stop(old)
                    lane.Checks(week, out, thermal).check()

            guard = Guard()

            def work():
                from w39_leg40 import JOBS
                from w39_week41 import JOBS as week41_jobs
                from w39_week42 import JOBS as week42_jobs

                if job in week42_jobs:
                    from w39_week42_gpu import run as week42_run

                    return week42_run(week, out, job, guard)

                if job in week41_jobs and job not in JOBS:
                    from w39_week41_gpu import run as week41_run

                    return week41_run(week, out, job, guard)

                if job in JOBS:
                    from w39_leg40_gpu import run as leg40

                    return leg40(week, out, job, guard)
                if job == "Q37-coso-vectors":
                    from w39_coso_vectors import run as coso_vectors

                    return coso_vectors(week, out, name, guard)
                if job in ("Q42", "G19"):
                    from w39_selected_field import run as selected

                    return selected(week, out, name, "B" if job == "Q42" else "W", guard)
                if job in ("G25", "Q46"):
                    from w39_rosters import registered_blog_sentences
                    from w39_selected_field import GATE

                    gate = week / "cards/TP101/gate/gate.json"
                    gpu.require_pin(gate, GATE)
                    fields = lane.read(gate)["parameters"]
                    if [(k, v["wording"]) for k, v in fields.items() if v["ask"]] != [("loss_named", 2)]:
                        raise ValueError("Blog field or wording differs from TP101")
                    items = registered_blog_sentences(week, guard.check)
                    role = "W" if job == "G25" else "B"
                    key = role + "-loss_named"
                    receipt = arm(week, out / key, items, role, "loss_named", guard)
                    return dict(aggregate(out, items, {key: receipt}), gatePin=GATE)
                if job == "Q38-embeddings":
                    return {"definitionEmbeddings": embeds(out, guard)}
                if job in {"Q37s", "Q37"}:
                    from w39_frozen import run as frozen

                    return frozen(week, out, name or "stories", guard)
                if job in ("Q38", "G17"):
                    items = pilot(week)
                    roles = ["W"] if job == "G17" else ["B", "C"]
                elif job in ("Q43", "G20"):
                    items = copied(week, "Q30-change")
                    roles = ["B" if job == "Q43" else "W"]
                elif job == "G13r":
                    items = changed_g13(week, guard.check)
                    roles = ["W"]
                elif job == "G23":
                    from w39_rosters import isear_sentences

                    items = isear_sentences(week)
                    roles = ["W"]
                elif job == "G24":
                    from w39_local_blog_need import roster

                    items = roster(week, guard.check)
                    roles = ["W"]
                elif job == "G26":
                    from w39_rosters import forum_isear_need

                    items = forum_isear_need(week)
                    roles = ["W"]
                elif job in ("G27", "Q51"):
                    from w39_talk_order import roster

                    items = roster(week, job, guard.check)
                    roles = ["W" if job == "G27" else "B"]
                elif job in ("Q45", "Q24b"):
                    items = blogs(week, job, guard.check)
                    roles = ["B"]
                else:
                    raw = (
                        copied(week, name)
                        if job.startswith("G")
                        else staged(week, name)
                    )
                    items = select(raw, job, name)
                    roles = (
                        ["W"]
                        if job.startswith("G")
                        else ["B", "C"]
                        if job in ("Q40", "Q44")
                        else ["B"]
                    )
                if not items:
                    raise ValueError("Empty eligible roster")
                sets = {}
                for role in roles:
                    if job in ("Q38", "G17"):
                        kinds = ["joint"] if role == "C" else ["joint", *FIELDS]
                    else:
                        kinds = [
                            "sentence"
                            if job in ("G13r", "G23")
                            else "features"
                            if job in ("Q41", "G22", "Q24b")
                            else "direct"
                            if job in ("Q40", "G21")
                            else "skill"
                            if job == "Q44"
                            else "need"
                        ]
                    with (
                        lane.lease(old / "TP61-vector-cpu.lock")
                        if role == "C"
                        else contextlib.nullcontext()
                    ):
                        for kind in kinds:
                            key = role + "-" + kind
                            subset = (
                                [
                                    r
                                    for r in items
                                    if r["kind"] == "long" and r["complete"]
                                ]
                                if job == "Q40" and role == "C"
                                else items
                            )
                            sets[key] = arm(week, out / key, subset, role, kind, guard)
                if job == "Q40":
                    result = aggregate(
                        out,
                        items,
                        {k: v for k, v in sets.items() if k.startswith("B-")},
                    )
                    result["CCompleteWritersLong"] = sets["C-direct"]
                else:
                    result = aggregate(out, items, sets)
                if job in ("Q24b", "G13r"):
                    result["priorCompleteRows"] = 52145 if job == "G13r" else 240842
                return result

            while True:
                check(week, block)
                try:
                    result = work()
                    break
                except lane.Pause as exc:
                    if (
                        os.name != "nt"
                        or str(exc) != "Available commit reached the 8 GiB floor"
                    ):
                        raise
                    from day_resume import commit_partition

                    repo = week.parent.parent
                    sys.path.insert(0, str(repo.parent / "SoundingLine/sounding-line"))

                    def memory_event(state, repo=repo):
                        lane.append(
                            week / "workstation-memory.jsonl",
                            {
                                "at": lane.now(),
                                "job": job,
                                "state": state,
                                "availableGiB": lane.commit_free_gib(),
                                **commit_partition(repo, week),
                            },
                        )

                    memory_event("pause")
                    model = (
                        lane.read(old / "jobs/G12/W/first100.json")["residentBytes"]
                        / 2**30
                    )
                    while lane.commit_free_gib() <= 8 + model:
                        check(week, block)
                        thermal.check()
                        time.sleep(15)
                    memory_event("resume")
            guard.check()
            lane.write(
                out / "done.json",
                {**result, "at": lane.now(), "owner": lane.read(out / "owner.json")},
            )
    return 0


if __name__ == "__main__":
    week = Path(sys.argv[1])
    try:
        raise SystemExit(
            run(week, *sys.argv[2:4])
            if len(sys.argv) > 3
            else run(week, sys.argv[2], None)
        )
    except lane.Busy:
        raise SystemExit(74)
    except Park:
        raise SystemExit(76)
    except (SafetyStop, RuntimeError) as exc:
        if isinstance(exc, SafetyStop) or "Thermal" in str(exc) or "STOP" in str(exc):
            lane.write(week / "SAFETY_STOP", {"reason": str(exc), "at": lane.now()})
        if "Reader C leaves less than 15 GB" in str(exc):
            raise SystemExit(75)
        raise
