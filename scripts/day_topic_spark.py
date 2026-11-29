"""One-thread TP80 preparation on Spark. The export contains aggregate vectors only."""

import argparse
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import word_table_lane as lane

ROOT = Path("/home/agent/tompathy-open")
DAY = ROOT / "day-20261128"
OLD = ROOT / "rapid-20261127"
SOURCE = "258d14c8405973cb7db874895a18a46e054241c3638e89d39bf73aef7941f02d"
JOIN = "325e50a56fd4d84da7d58321c39a88567e5907770bdaaa1b7ba064442710eff2"
HEAD = "7f5bfe1ff5ab5e4a0b93072bb7e1f54f73466ab01ade90fc2ad2c4041d12e7ae"
Q20 = "d7520ece843c5805b26be7b746c452eedc09b71940b263ed241251bed33bcaef"
OUT = DAY / "TP80-spark-a"
LOCK = OLD / "TP61-vector-cpu.lock"
END = 1795968000


def bound(path, expected):
    if lane.pin(path) != expected:
        raise ValueError("Changed pinned source " + path.name)
    return path


def guard(out=OUT):
    if time.time() >= END or any(
        (p / "STOP").exists()
        for p in (
            out,
            DAY,
            OLD,
            ROOT / "week-20261122",
            ROOT / "person-teacher-20261121",
            ROOT / "word-table-20261120",
        )
    ):
        raise RuntimeError("Owner stop or cutoff")


def available():
    value = next(
        line.split()[1]
        for line in Path("/proc/meminfo").read_text().splitlines()
        if line.startswith("MemAvailable:")
    )
    return int(value) / 1024**2


def c_resident():
    return any(
        m["name"] == "qwen3.5:122b"
        or m.get("digest")
        == "8b9d11d807c57feb1e2ecb0d6cbf40334c37dcc3523bed5540af4f927f112a37"
        for m in lane.core.api("ps", timeout=8)["models"]
    )


def build(check):
    import numpy as np
    from day_topic import plant, prepare_fold

    src = OLD / "TP61-vectors-b"
    receipt = lane.read(bound(src / "receipt.json", SOURCE))
    if (
        lane.read(src / "complete.json") != {"sourceReceiptPin": SOURCE}
        or receipt["rosterPin"] != JOIN
        or receipt["q20SourceReceiptPin"] != Q20
    ):
        raise ValueError("Original vector preparation differs")
    matrix = np.load(
        bound(src / "openings.npy", receipt["localScratch"]["vectors"]), mmap_mode="r"
    )
    keys = np.load(
        bound(src / "opening-ids.npy", receipt["localScratch"]["ids"]),
        allow_pickle=False,
    )
    if (
        matrix.shape != (336040, 384)
        or len(keys) != len(matrix)
        or matrix.dtype != np.float32
    ):
        raise ValueError("Original vector dimensions differ")
    ix = {k: i for i, k in enumerate(keys.tolist())}
    with np.load(bound(ROOT / "week-20261122/models/tags.npz", HEAD)) as f:
        w, bias = f["weights"].astype(float), f["bias"].astype(float)
    with np.load(
        bound(src / "export/author-index.npz", receipt["files"]["author-index.npz"])
    ) as f:
        people = f["authors"].astype(str)
        original = {k: f[k] for k in ("all", "date0", "date1", "worry0", "worry1")}
    fd, who, half, wh, row = [], [], [], [], []
    with gzip.open(
        bound(OLD / "inputs/TP61-author-order.jsonl.gz", JOIN), "rt", encoding="utf8"
    ) as stream:
        for i, line in enumerate(stream):
            if i % 100 == 0:
                check()
            name, sides = json.loads(line)
            if name != people[i]:
                raise ValueError("Author order differs")
            fd.append(hashlib.sha256(("TP80:fold:" + name).encode()).digest()[0] % 2)
            for h, part in enumerate(sides):
                for key, rate, side in part:
                    row.append(ix[key.encode("ascii")])
                    who.append(i)
                    half.append(h)
                    wh.append(
                        side
                        if rate is not None
                        and side is not None
                        and original["worry0"][i] > 0
                        else -1
                    )
    who, half, wh, row, fd = map(np.asarray, (who, half, wh, row, fd))
    n = len(people)
    if len(row) != 372842 or n != 5428 or len(fd) != n or len(set(row)) != len(keys):
        raise ValueError("Opening occurrence roster differs")
    for k, mask in (
        ("all", who >= 0),
        ("date0", half == 0),
        ("date1", half == 1),
        ("worry0", wh == 0),
        ("worry1", wh == 1),
    ):
        if not np.array_equal(np.bincount(who[mask], minlength=n), original[k]):
            raise ValueError("Split counts differ: " + k)
    base = {}
    for h in (0, 1):
        k = f"worry{h}"
        file = f"mean-{k}.npz"
        with np.load(bound(src / "export" / file, receipt["files"][file])) as f:
            base[k] = f["x"]
    direction, constants = plant(
        (original["worry0"] > 0) & (original["worry1"] > 0), base, w
    )
    export = OUT / "export"
    export.mkdir()
    files = {}

    def save(name, data):
        path = export / name
        with path.open("xb") as dest:
            np.savez_compressed(dest, **data)
        files[name] = lane.pin(path)
        lane.write(OUT / "completed-files.json", files)

    save(
        "plant.npz", {"constants": constants, "direction": direction, "authorFold": fd}
    )
    for k in (100, 30, 300):
        for planted in (False, True):
            for f in (0, 1):

                def progress(step, k=k, planted=planted, f=f):
                    lane.write(
                        OUT / "progress.json",
                        {
                            "at": lane.now(),
                            "k": k,
                            "planted": planted,
                            "heldFold": f,
                            "passNumber": step,
                        },
                    )

                result = prepare_fold(
                    matrix,
                    row,
                    who,
                    half,
                    wh,
                    fd,
                    k,
                    f,
                    w,
                    bias,
                    direction,
                    constants,
                    planted,
                    check,
                    progress,
                )
                save(f"k{k}-{'plant' if planted else 'held'}-{f}.npz", result)
    return {
        "source": SOURCE,
        "tagHead": HEAD,
        "roster": JOIN,
        "files": files,
        "authors": n,
        "occurrences": len(who),
        "uniqueOpenings": len(keys),
    }


def work(registration, *, out=OUT, job="TP80-spark", calculate=build):
    os.setpriority(os.PRIO_PROCESS, 0, 15)
    os.sched_setaffinity(0, {max(os.sched_getaffinity(0))})
    with lane.lease(LOCK):
        guard(out)
        if (
            c_resident()
            or available() < 14
            or shutil.disk_usage(DAY).free < 1_000_000_000
        ):
            return 75
        if any(
            os.environ.get(k) != "1"
            for k in (
                "OPENBLAS_NUM_THREADS",
                "MKL_NUM_THREADS",
                "OMP_NUM_THREADS",
                "NUMEXPR_NUM_THREADS",
            )
        ):
            raise ValueError("One numerical thread required before import")
        import numpy as np

        if (
            not np.all(np.eye(4) @ np.ones(4) == 1)
            or len(list(Path("/proc/self/task").iterdir())) != 1
        ):
            raise ValueError("One native numerical thread required")
        out.mkdir()
        owner = dict(lane.identity(), registration=registration, job=job, at=lane.now())
        lane.write(out / "owner.json", owner)
        try:
            with lane.core.Guard(
                out, 24, deadline=time.monotonic() + END - time.time()
            ) as thermal:
                last = 0

                def check():
                    nonlocal last
                    guard(out)
                    thermal.check()
                    if time.monotonic() - last > 5:
                        if available() < 8 or c_resident():
                            raise RuntimeError(
                                "CPU headroom floor or resident reader C"
                            )
                        last = time.monotonic()

                check()
                result = calculate(check)
                check()
            lane.write(
                out / "receipt.json",
                {"owner": owner, "at": lane.now(), "result": result},
            )
            lane.write(
                out / "complete.json",
                {"sourceReceiptPin": lane.pin(out / "receipt.json")},
            )
        except Exception as exc:
            lane.write(
                out / "failed.json",
                {"owner": owner, "at": lane.now(), "error": str(exc)},
            )
            raise
    return 0


def serve(registration, *, out=OUT, job="TP80-spark", script=__file__):
    ctl = DAY / (job + "-admission")
    ctl.mkdir(exist_ok=True)
    with lane.lease(ctl / "observer.lock"):
        if (ctl / "armed.json").exists() or out.exists():
            raise ValueError("Existing observer or run")
        lane.write(
            ctl / "armed.json",
            {"owner": lane.identity(), "registration": registration, "at": lane.now()},
        )
        try:
            while True:
                guard(out)
                prior_finished = (
                    (DAY / "jobs/Q36/C/complete.json").exists()
                    or (DAY / "jobs/Q36/C/skipped.json").exists()
                    or (DAY / "jobs/Q36/released.json").exists()
                )
                if prior_finished and not c_resident() and available() >= 14:
                    p = subprocess.run(
                        [sys.executable, "-B", script, "work", registration],
                        check=False,
                    )
                    if out.exists():
                        owner = lane.read(out / "owner.json")
                        stat = Path("/proc") / str(owner["pid"]) / "stat"
                        if (
                            stat.exists()
                            and stat.read_text().rsplit(")", 1)[1].split()[19]
                            == owner["startTicks"]
                        ):
                            raise RuntimeError("Original native worker still lives")
                        with lane.lease(LOCK):
                            lane.write(
                                out / "released.json",
                                {
                                    "owner": owner,
                                    "exitCode": p.returncode,
                                    "nativeExited": True,
                                    "cpuLeaseReacquired": True,
                                    "at": lane.now(),
                                },
                            )
                        if p.returncode:
                            raise RuntimeError("Worker failed; preserve saved folds")
                        return
                    if p.returncode != 75:
                        raise RuntimeError("Worker failed before acquiring its slot")
                time.sleep(30)
        except Exception as exc:
            lane.write(ctl / "stopped.json", {"error": str(exc), "at": lane.now()})
            raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("work", "serve"))
    parser.add_argument("registration")
    args = parser.parse_args()
    config = lane.read(bound(DAY / "TP80-spark.json", args.registration))
    code = Path(__file__).resolve().parent
    if (
        code.name != config["commit"]
        or config["source"] != SOURCE
        or config["cutoff"] != END
    ):
        raise ValueError("Incorrect frozen worker")
    for name, h in config["files"].items():
        bound(code / name, h)
    try:
        sys.exit((work if args.action == "work" else serve)(args.registration))
    except lane.Busy:
        if args.action == "work" and not OUT.exists():
            sys.exit(75)
        raise
