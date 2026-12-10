"""Workstation transfer lane and one-core Spark source/replay/card lane for R39."""

import importlib.util
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import word_table_lane as lane
from w39_lock import END, Park, SafetyStop, check
from w39_source import source

REMOTE = "/home/agent/tompathy-open/week-20261129"
os.environ.update(
    {
        k: "1"
        for k in (
            "OMP_NUM_THREADS",
            "MKL_NUM_THREADS",
            "OPENBLAS_NUM_THREADS",
            "NUMEXPR_NUM_THREADS",
        )
    }
)


def fetch(week, name):
    folder = week / "copies"
    folder.mkdir(exist_ok=True, parents=True)
    marker = name + ".json"
    remote = REMOTE + "/copies/"
    options = ["-o", "BatchMode=yes"]
    if config := os.environ.get("W39_SPARK_SSH_CONFIG"):
        options += ["-F", config]
    probe = subprocess.run(
        ["ssh", *options, "spark", "test", "-f", remote + marker],
        check=False,
    )
    if probe.returncode == 1:
        return 75
    probe.check_returncode()
    tmp = folder / (marker + ".partial")
    scp = lambda src, dst: subprocess.run(
        ["scp", "-q", *options, src, str(dst)], check=True
    )
    scp("spark:" + remote + marker, tmp)
    registered = os.environ.get("W39_FETCH_MARKER_PIN")
    if registered and lane.pin(tmp) != registered:
        raise ValueError("Transfer marker differs from registration")
    rec = lane.read(tmp)
    expected = name + ".jsonl.gz"
    if rec["file"] != expected:
        raise ValueError("Unexpected transfer member")
    file = folder / expected
    part = file.with_suffix(".partial")
    scp("spark:" + remote + expected, part)
    if lane.pin(part) != rec["pin"]:
        raise ValueError("Remote input transfer hash differs")
    os.replace(part, file)
    os.replace(tmp, folder / marker)
    return 0


def upload(week, name):
    folder = week / "copies"
    if name == "TP125-counts":
        from w39_leg40_forum import prepare
        from w39_lock import check

        names = [prepare(week, lambda: check(week))]
        dest = REMOTE + "/copies"
    elif name == "G36-profile":
        from w39_leg40_blind import prepare

        names = [prepare(week)]
        dest = REMOTE + "/copies"
    elif name in ("events", "blog-order", "event-targets", "key-timing", "isear-agreement"):
        meta = lane.read(folder / (name + ".json"))
        src = folder / meta["file"]
        if meta["pin"] != lane.pin(src):
            raise ValueError("Prepared numeric input differs")
        names = [src, folder / (name + ".json")]
        dest = REMOTE + "/copies"
    elif name == "carry":
        src = folder / "carry"
        manifest = lane.read(src / "manifest.json")
        for file, h in manifest["files"].items():
            if Path(file).name != file or lane.pin(src / file) != h:
                raise ValueError("Carried output hash differs")
        names = [src / file for file in manifest["files"]] + [src / "manifest.json"]
        dest = REMOTE + "/copies/carry"
    else:
        job = week / "jobs" / name
        rec = lane.read(job / "done.json")
        if lane.pin(job / "rows.jsonl") != rec["rowsPin"]:
            raise ValueError("Completed workstation rows differ")
        if name == "G32":
            from w39_leg40_arguments import roster_ids, scores

            scores(week, name, roster_ids(week))
        names = [job / "rows.jsonl", job / "done.json"]
        dest = REMOTE + "/jobs/" + name
    run = lambda *args: (
        subprocess.run(list(args), check=True, capture_output=True, text=True).stdout
    )
    options = ["-o", "BatchMode=yes"]
    if config := os.environ.get("W39_SPARK_SSH_CONFIG"):
        options += ["-F", config]
    ssh = lambda *args: run("ssh", *options, "spark", *args)
    ssh("mkdir", "-p", dest)
    for local in names:
        expected = lane.pin(local)
        final = dest + "/" + local.name
        tmp = final + ".partial-" + expected
        if (
            subprocess.run(
                ["ssh", *options, "spark", "test", "-f", final],
                check=False,
            ).returncode
            == 0
        ):
            if ssh("sha256sum", final).split()[0] != expected:
                raise ValueError("Earlier transfer differs")
            continue
        run("scp", "-q", *options, str(local), "spark:" + tmp)
        if ssh("sha256sum", tmp).split()[0] != expected:
            raise ValueError("Uploaded artifact differs")
        ssh("mv", "-n", tmp, final)
        if ssh("sha256sum", final).split()[0] != expected:
            raise ValueError("Final remote artifact differs")
    marker = folder / (name + "-uploaded.json")
    marker.parent.mkdir(parents=True, exist_ok=True)
    lane.write(
        marker, {"files": {p.name: lane.pin(p) for p in names}, "at": lane.now()}
    )


def guarded_child(cmd, guard, *, env=None):
    # The counted parent holds its lease and checks resource floors throughout the child fit.
    flags = subprocess.BELOW_NORMAL_PRIORITY_CLASS if os.name == "nt" else 0
    with subprocess.Popen(cmd, start_new_session=os.name != "nt", creationflags=flags, env=env) as proc:
        try:
            while True:
                guard()
                try:
                    return proc.wait(timeout=4)
                except subprocess.TimeoutExpired:
                    continue
        finally:
            if proc.poll() is None:
                if os.name == "nt":
                    subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], check=False,
                                   stdout=subprocess.DEVNULL)
                    proc.wait()
                else:
                    os.killpg(proc.pid, signal.SIGTERM)
                    try:
                        proc.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        os.killpg(proc.pid, signal.SIGKILL)
                        proc.wait()


def work(week, kind, name):
    block = Path(os.environ["W39_BLOCK_DIR"])
    check(week, block)
    attempt = block / (kind + "-" + name + "-audit")
    attempt.mkdir(parents=True, exist_ok=True)
    guard = lambda: check(week, block)
    if os.name == "nt":
        from tompathy_engine.eval.back_half.resources import (
            benchmark_priority,
        )
        from tompathy_engine.eval.back_half.resources import (
            guard as mem,
        )

        benchmark_priority(1)
        if kind == "fetch":
            return fetch(week, name)
        if kind == "upload":
            upload(week, name)
            return 0
        if kind not in ("card40", "card41", "card42") and (kind != "prepare" or name not in ("events", "blog-order", "carry", "TP75-blog-agreement", "event-targets", "key-timing", "isear-agreement")):
            raise ValueError("Unexpected workstation unit")
        repo = week.parent.parent
        spec = importlib.util.spec_from_file_location(
            "r39_counted", Path(__file__).with_name("engine-two-day-job.py")
        )
        counted = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(counted)
        os.chdir(repo)

        def cpu_guard():
            guard()
            mem()

        try:
            with counted.lease(
                repo.parent / "SoundingLine/sounding-line",
                attempt,
                card="ToMpathy-R" + kind[4:] + "-" + name if kind in ("card40", "card41", "card42") else "ToMpathy-R39-event-input",
            ):
                if kind == "card42":
                    from w39_week42 import card

                    cpu_guard()
                    return card(week, name, cpu_guard)
                if kind == "card41":
                    from w39_week41 import card

                    cpu_guard()
                    return card(week, name, cpu_guard)
                if kind == "card40":
                    from w39_leg40 import card

                    cpu_guard()
                    return card(week, name, cpu_guard)
                if name == "events":
                    from w39_event import prepare
                elif name == "event-targets":
                    from w39_transfer import prepare
                elif name == "key-timing":
                    from w39_key_timing import prepare
                elif name == "isear-agreement":
                    from w39_isear_agreement import prepare
                elif name == "blog-order":
                    from w39_rosters import prepare_order as prepare
                elif name == "TP75-blog-agreement":
                    from w39_blog_prefix import prepare
                else:
                    from w39_carry import prepare
                prepare(week, cpu_guard)
        except (RuntimeError, FileExistsError) as exc:
            if (
                isinstance(exc, FileExistsError)
                or "Shared CPU slot" in str(exc)
                or "Resource gate" in str(exc)
            ):
                return 75
            raise
        return 0

    import day_topic_spark as host

    host.END = END
    if host.END != END:
        raise ValueError("Wrong inherited lock")
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    if os.getpriority(os.PRIO_PROCESS, 0) < 10:
        os.setpriority(os.PRIO_PROCESS, 0, 10)
    with lane.lease(host.LOCK):
        guard()
        host.guard(attempt)
        if host.available() < 14 or host.c_resident():
            return 75
        with lane.core.Guard(
            attempt, 0, deadline=time.monotonic() + END - time.time()
        ) as thermal:
            last = 0

            def check_cpu():
                nonlocal last
                guard()
                host.guard(attempt)
                thermal.check()
                if time.monotonic() - last > 3:
                    last = time.monotonic()
                    if host.available() < 8 or host.c_resident():
                        raise lane.Busy("Spark CPU memory floor or reader C")

            check_cpu()
            if kind == "card42":
                from w39_week42 import card

                return card(week, name, check_cpu)
            if kind == "card41":
                from w39_week41 import card

                return card(week, name, check_cpu)
            if kind == "card40":
                from w39_leg40 import card

                return card(week, name, check_cpu)
            if kind == "source":
                from w39_rosters import save_texts, staged

                source(week, name, check_cpu)
                if name in (
                    "foundational-need-support",
                    "cosowell-release-2",
                    "real-world-worry-waves",
                ):
                    save_texts(week / "copies", name, staged(week, name))
            elif kind == "prepare" and name == "G27-order":
                from w39_talk_order import prepare

                prepare(week, check_cpu)
            elif kind == "prepare" and name == "TP108-inputs":
                from w39_standing_inputs import prepare

                prepare(week, check_cpu)
            elif kind == "marked":
                from w39_rosters import marked, save_texts

                save_texts(week / "copies", "Q30-change", marked(week, check_cpu))
            elif kind == "replay":
                bundle = week / "bundle"
                folder = week / "replay"
                folder.mkdir(exist_ok=True)
                ok = folder / (name + ".ok")
                if not ok.is_file():
                    dest = folder / (name + ".candidate")
                    interpreter = sys.executable
                    replay_name = name
                    if os.environ.get("W39_PINNED_REPLAY") == "1" and name in ("slopes", "settings", "settings_ext"):
                        interpreter = str(week / "replay-pins/bin/python")
                        replay_name = name + "-pinned-retry"
                        subprocess.run([interpreter, "-c", "import numpy,scipy; assert (numpy.__version__,scipy.__version__)==('2.5.3','1.18.1')"], check=True)
                    code = guarded_child(
                        [
                            interpreter,
                            "-B",
                            str(bundle / "tools39/replay.py"),
                            name,
                            "--keep",
                            str(folder / (replay_name + ".tsv")),
                            "--ok",
                            str(dest),
                        ],
                        check_cpu,
                    )
                    if code:
                        return code
                    check_cpu()
                    os.replace(dest, ok)
            elif kind == "card":
                import resource

                sys.path.insert(0, str(week / "bundle/ops"))
                if name in ("TP95", "TP103a"):
                    from w39_event import measure
                elif name in ("TP92a", "TP92b", "TP92c", "TP92d", "TP92e"):
                    from w39_episodes import measure
                elif name == "TP94h":
                    from w39_waves import measure
                else:
                    from w39_cards import measure
                t = time.monotonic()
                peak = 0.0
                if name in ("TP94a","TP94bcde","TP94f","TP94g","TP107a","TP107b","TP107c","TP107d","TP97a","TP97b","TP97c","TP97d",
                            "TP100-events","TP113-TP100-tags-in","TP100-stories","TP109-waves-scales","TP109-support-balances","TP109-support-items","TP110-TP100-agreed","TP102c-chat","TP102c-events","TP108a-observed","TP106","TP77-isear","TP109-wave-event-impact","TP110-TP92c-shuffles","TP113-TP92c-length","TP113-TP92c-study",
                            "TP109-wave-concern-items","TP110-TP102c-agreed-chat","TP110-TP102c-agreed-events",
                            "TP113-TP102c-tags-in-chat","TP113-TP102c-tags-in-events","TP105-opening-count",
                            "TP113-TP100-stories-tags-in","TP110-TP100-stories-agreed","TP109-coso-social",
                            "TP113-TP102c-length-chat","TP113-TP102c-length-events"):
                    saved = attempt / "worker-result.json"
                    code = guarded_child([sys.executable,"-B",str(Path(__file__).with_name("w39_study_worker.py")),
                                          str(week),name,str(saved)],check_cpu)
                    if code:
                        return code
                    completed = lane.read(saved)
                    result, peak = completed["result"], completed["peakGiB"]
                else:
                    result = measure(week, name, check_cpu)
                out = week / "cards" / name
                out.mkdir(exist_ok=True, parents=True)
                check_cpu()
                lane.write(
                    out / "checks.json",
                    {
                        "counts": result["counts"],
                        "control": result["control"],
                        "peakGiB": max(peak, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024**2),
                        "seconds": time.monotonic() - t,
                    },
                )
                import csv

                with (out / "table.tsv").open("w", encoding="utf8", newline="") as f:
                    writer = csv.writer(f, delimiter="\t")
                    writer.writerow(("quantity", "value"))

                    def walk(value, path):
                        if isinstance(value, dict):
                            for k, v in value.items():
                                walk(v, path + [str(k)])
                        elif isinstance(value, list):
                            for k, v in enumerate(value):
                                walk(v, path + [str(k)])
                        else:
                            writer.writerow(("/".join(path), value))

                    walk(result, [])
                lane.write(out / "result.json", result)
            else:
                raise ValueError("Unexpected Spark CPU unit")
    return 0


if __name__ == "__main__":
    week, kind, name = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    try:
        raise SystemExit(work(week, kind, name))
    except lane.Busy:
        raise SystemExit(75)
    except Park:
        raise SystemExit(76)
    except (RuntimeError, SafetyStop) as exc:
        if isinstance(exc, SafetyStop) or "Thermal" in str(exc) or "STOP" in str(exc):
            lane.write(week / "SAFETY_STOP", {"at": lane.now(), "reason": str(exc)})
        raise
