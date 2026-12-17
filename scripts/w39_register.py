"""Build the versioned four-lane registration and the private, byte-identical code snapshots."""

import hashlib
import json
import subprocess
from pathlib import Path

from w39_lock import END
from w39_source import COSO, MARKERS, PRIDE, SUPPORT, WAVES

ROOT = Path(__file__).resolve().parents[1]
WEEK = ROOT / ".local/week-20261129"
PUBLIC = ROOT / "docs/exchange/r39/block-01"
PACKET = "TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-11-29.md"
ZIP = "docs/exchange/PREFLIGHT_2026-11-29.zip"
REMOTE = "/home/agent/tompathy-open/week-20261129"
SCRIPTS = [
    "word_table_lane",
    "spark-reader-job",
    "rapid_gpu",
    "rapid_blog_gpu",
    "rapid_sentences",
    "rapid_marks",
    "rapid_q24b",
    "rapid_nulls",
    "day_gpu",
    "day_need",
    "day_topic_spark",
    "day_archive_jobs",
    "week_spark",
    "day_mark_cells",
    "day_mark_cells_check",
    "day_loss_need_check",
    "day_need_agreement",
    "day_need_agreement_check",
    "day_standing_prefix_check",
]
REPLAYS = [
    "own_cross",
    "cell_contrast",
    "cell_contrast_chat",
    "waves",
    "mantel",
    "keys_carry",
    "keys_carry_chat",
    "shape",
    "slopes",
    "slopes_ext",
    "settings",
    "settings_ext",
    "tworates",
    "crosslag",
    "leadlag",
    "taught",
    "band",
    "mix",
    "model_compare",
]
DRIVERS = {"gpu": "scripts/w39_gpu.py", "cpu": "scripts/w39_cpu.py"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def dump(path, obj):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(
        json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False)
        + "\n",
        encoding="utf8",
        newline="\n",
    )


def freeze(block=1, destination=PUBLIC, hosts=("workstation", "spark"), draft=False, extra_scripts=()):
    tracked = subprocess.check_output(
        ["git", "ls-files", "scripts", "engine/tompathy_engine"], cwd=ROOT, text=True
    ).splitlines()
    new = sorted(
        p.relative_to(ROOT).as_posix()
        for p in (ROOT / "scripts").glob("w39_*")
        if p.suffix in (".py", ".json")
    )
    all_names = sorted({p for p in tracked if p.endswith(".py")} | set(new) | {"scripts/tp197_line.py"})
    remote_codes = set(new) | {"scripts/" + n + ".py" for n in (*SCRIPTS, *extra_scripts)}
    remote_codes.update(
        "engine/tompathy_engine/" + n
        for n in (
            "__init__.py",
            "eval/__init__.py",
            "eval/readers/__init__.py",
            "eval/readers/tp31_teacher.py",
            "eval/readers/person_halves.py",
            "packs/__init__.py",
            "packs/trigger.py",
        )
    )
    for tag, files in (("workstation", all_names), ("spark", sorted(remote_codes))):
        if tag not in hosts:
            continue
        blobs = {name: (ROOT / name).read_bytes().replace(b"\r\n", b"\n") for name in files}
        pins = {name: sha(data) for name, data in blobs.items()}
        dest = WEEK / snapshot_name(block, tag, pins, draft)
        for name, data in blobs.items():
            copy = dest / name
            copy.parent.mkdir(parents=True, exist_ok=True)
            if (
                copy.exists()
                and copy.read_bytes() != data
                and (WEEK / "armed.json").exists()
            ):
                raise ValueError("Refusing to change an armed snapshot")
            if not copy.exists() or copy.read_bytes() != data:
                copy.write_bytes(data)
        dump(destination / (tag + "-code.json"), pins)
        dump(dest / "code.json", pins)
    return sha((ROOT / PACKET).read_bytes()), sha((ROOT / ZIP).read_bytes())


def snapshot_name(block, host, pins, draft):
    name = f"block-{block:02d}-{host}"
    if draft:
        return "draft-" + name + "-" + sha(json.dumps(pins, sort_keys=True).encode())[:16]
    return name


def build(lane, packet, bundle, block=1, destination=PUBLIC, draft=False):
    host, device = lane.split("_")
    remote = host == "spark"
    week = REMOTE if remote else WEEK.as_posix()
    pins = json.loads((destination / (host + "-code.json")).read_bytes())
    code = week + "/" + snapshot_name(block, host, pins, draft)
    exe = (
        "/home/agent/venvs/engine/bin/python"
        if remote
        else (ROOT / ".local/readers-venv/Scripts/python.exe").as_posix()
    )
    sd = week + f"/blocks/{block}/" + lane
    pythonpath = [
        code + "/scripts",
        code + "/engine",
    ]
    if remote:
        # Legacy standalone archive helpers on Spark import tp31_teacher by name.
        pythonpath.append(code + "/engine/tompathy_engine/eval/readers")
        pythonpath.append("/home/agent/tompathy-open/week-20261122/deps")
    env = {
        "PYTHONPATH": (":" if remote else ";").join(pythonpath),
        "PYTHONUTF8": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    if lane == "workstation_cpu":
        env["CUDA_VISIBLE_DEVICES"] = "-1"
    job = DRIVERS[device]
    u = []

    def add(
        id,
        args,
        ends,
        *,
        dependencies=(),
        files=(),
        hours=None,
        filler=False,
        module=None,
    ):
        module = module or job
        u.append(
            {
                "id": id,
                "cmd": [exe, "-B", job, week, *args],
                "script": module,
                "scriptPin": pins[module],
                "packetPin": packet,
                "bundlePin": bundle,
                "cwd": code,
                "expected": [week + "/" + s for s in ends],
                "needs": list(dependencies),
                "needs_files": [
                    f if f.startswith("/") else week + "/" + f for f in files
                ],
                "filler": filler,
                "estimatedHours": hours,
                "stop": "Week cutoff, STOP, thermal or disk floor. Workstation GPU waits at 8 GiB. CPU admission is counted.",
                "report": "docs/exchange/r48/R39-" + id + ".md",
            }
        )

    def gpu(id, src=None, hours=None, filler=False, files=()):
        add(
            id + ("-" + src if src else ""),
            [id, *([src] if src else [])],
            ["jobs/" + id + ("/" + src if src else "") + "/done.json"],
            files=files,
            hours=hours,
            filler=filler,
            module="scripts/w39_frozen.py"
            if id in ("Q37s", "Q37")
            else "scripts/w39_gpu.py",
        )

    def cpp(kind, name, out, dependencies=(), files=(), module=None):
        add(
            kind + "-" + name,
            [kind, name],
            [out],
            dependencies=dependencies,
            files=files,
            module=module,
        )

    if lane == "spark_gpu":
        gpu("Q37s", hours=0.1)
        gpu("Q38", hours=1.1)
        gpu("Q38-embeddings", hours=0.02)
        gpu("Q43", hours=5, files=["copies/Q30-change.json"])
        for job_, sets, hours in (
            ("Q37", [SUPPORT, WAVES, COSO], 0.1),
            ("Q39", [SUPPORT, WAVES, COSO], 3.2),
            ("Q41", [SUPPORT, WAVES], 1.4),
            ("Q40", [WAVES], 9.5),
            ("Q44", [PRIDE], 0.05),
        ):
            for s in sets:
                gpu(job_, s, hours / len(sets), files=["sources/" + s + ".json"])
        gpu("Q45", hours=37.7, filler=True, files=["copies/blog-order.json"])
        gpu("Q24b", hours=59.2, filler=True)
    elif lane == "workstation_gpu" and (WEEK / "workstation-gpu-hold.json").exists():
        pass  # The owner's hold survives block turnover.
    elif lane == "workstation_gpu":
        gpu("G17", hours=0.7)
        gpu("G20", hours=5.9, files=["copies/Q30-change.json"])
        for j, sets, h in (
            ("G18", [SUPPORT, WAVES, COSO], 3.8),
            ("G22", [SUPPORT, WAVES], 1.3),
            ("G21", [WAVES], 4),
        ):
            for s in sets:
                gpu(j, s, h / len(sets), files=["copies/" + s + ".json"])
        gpu("G13r", hours=30403 * 108.3 / 360000, filler=True)
    elif lane == "spark_cpu":
        for s in MARKERS:
            cpp(
                "source",
                s,
                "sources/" + s + ".json",
                files=[
                    "/home/agent/.local/share/sounding-line-archive/20261129-r39/"
                    + s
                    + "/STAGED.json"
                ],
                module="scripts/w39_source.py",
            )
        cpp(
            "marked",
            "Q30-change",
            "copies/Q30-change.json",
            module="scripts/w39_rosters.py",
        )
        for r in REPLAYS:
            cpp("replay", r, "replay/" + r + ".ok")
            u[-1]["operatorReplayPin"] = sha(
                (WEEK / "bundle" / ("pf_" + r + ".py")).read_bytes()
            )
        for card, replay, required, module in (
            *((card, operator, ["jobs/Q37/" + SUPPORT + "/done.json", "sources/" + SUPPORT + ".json"], "w39_episodes")
              for card, operator in (("TP92a", "own_cross"), ("TP92c", "cell_contrast"), ("TP92d", "own_cross"))
              if block >= 2),
            ("TP95", "own_cross", ["copies/events.json"], "w39_event"),
            (
                "TP96",
                "own_cross",
                ["copies/events.json", "copies/carry/manifest.json"],
                "w39_cards",
            ),
            ("TP103a", "cell_contrast", ["copies/events.json"], "w39_event"),
            (
                "TP103b",
                "own_cross",
                ["copies/events.json", "copies/carry/manifest.json"],
                "w39_cards",
            ),
            ("TP104a", "own_cross", ["jobs/Q37s/done.json"], "w39_story"),
            ("TP104b", "cell_contrast", ["jobs/Q37s/done.json"], "w39_cards"),
            ("TP104c", None, ["jobs/Q37s/done.json"], "w39_age"),
            (
                "TP99",
                "mantel",
                [
                    "jobs/Q38-embeddings/definitions-done.json",
                    "copies/carry/manifest.json",
                ],
                "w39_meaning",
            ),
            ("TP82", None, ["copies/carry/manifest.json"], "w39_carry"),
            ("TP84", None, ["copies/carry/manifest.json"], "w39_loss_comparison"),
            (
                "TP101",
                None,
                [
                    "jobs/Q38/done.json",
                    "jobs/G17/done.json",
                    "copies/carry/manifest.json",
                ],
                "w39_field_gate",
            ),
        ):
            deps = ["replay-" + replay] if replay else []
            cpp(
                "card",
                card,
                "cards/" + card + "/result.json",
                dependencies=deps,
                files=required + (["replay/" + replay + ".ok"] if replay else []),
                module="scripts/" + module + ".py",
            )
    else:
        if block >= 2:
            cpp("prepare", "TP75-blog-agreement", "cards/TP75-blog-agreement/table.json",
                module="scripts/w39_blog_prefix.py")
        for s in ["Q30-change", SUPPORT, WAVES, COSO]:
            cpp("fetch", s, "copies/" + s + ".json")
        for s, ext in (
            ("events", "json"),
            ("blog-order", "json"),
            ("carry", "manifest.json"),
        ):
            path = (
                "copies/carry/manifest.json"
                if s == "carry"
                else "copies/" + s + "." + ext
            )
            cpp("prepare", s, path)
            cpp(
                "upload",
                s,
                "copies/" + s + "-uploaded.json",
                dependencies=["prepare-" + s],
                files=[path],
            )
        for j in ["G17", "G20"]:
            cpp(
                "upload",
                j,
                "copies/" + j + "-uploaded.json",
                files=["jobs/" + j + "/done.json"],
            )
        for j, sets in (
            ("G18", [SUPPORT, WAVES, COSO]),
            ("G22", [SUPPORT, WAVES]),
            ("G21", [WAVES]),
        ):
            for s in sets:
                cpp(
                    "upload",
                    j + "/" + s,
                    "copies/" + j + "/" + s + "-uploaded.json",
                    files=["jobs/" + j + "/" + s + "/done.json"],
                )
                u[-1]["id"] = u[-1]["id"].replace("/", "-")
    return {
        "block": block,
        "lane": lane,
        "week": week,
        "cwd": code,
        "state_dir": sd,
        "deadline_unix": END,
        "code": {
            "code.json": sha((destination / (host + "-code.json")).read_bytes()),
            **{
                n: pins[n]
                for n in {x["script"] for x in u}
                | {job, "scripts/w39_runner.py", "scripts/w39_lock.py"}
            },
        },
        "environment": env,
        "units": u,
    }


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare-local-block-two", action="store_true")
    if parser.parse_args().prepare_local_block_two:
        prepare_local_block_two()
        return
    packet, bundle = freeze()
    for device in ("spark_gpu", "spark_cpu", "workstation_gpu", "workstation_cpu"):
        plan = build(device, packet, bundle)
        dump(PUBLIC / (device + ".json"), plan)
    import w39_questions
    from w39_rate import protocol

    questions = w39_questions.registered()
    for name in ("direct", "skill", "need", "features", "sentence"):
        prompt, schema, _ = protocol(name)
        questions[name] = {
            "prompt": prompt,
            "schema": schema,
            "promptPin": sha(prompt.encode()),
            "schemaPin": sha(json.dumps(schema, sort_keys=True).encode()),
        }
    dump(PUBLIC / "questions.json", questions)


def prepare_local_block_two():
    """Prepare the CPU carry retry separately from either block's armed registration."""
    from w39_runner import verify

    if not (WEEK / "workstation-gpu-hold.json").is_file():
        raise ValueError("This draft requires the owner's workstation GPU hold")
    previous = json.loads((WEEK / "blocks/1/workstation_cpu/status.json").read_bytes())
    if previous["units"]["prepare-carry"]["state"] != "failed":
        raise ValueError("The first attempt must have a recorded failure")
    dest = WEEK / "drafts/block-02-local"
    packet, bundle = freeze(2, dest, hosts=("workstation",), draft=True)
    cpu = build("workstation_cpu", packet, bundle, 2, dest, draft=True)
    chosen = ["prepare-carry", "upload-carry", "prepare-TP75-blog-agreement"]
    available = {u["id"]: u for u in cpu["units"]}
    cpu["units"] = [available[key] for key in chosen]
    if any(Path(p).exists() for u in cpu["units"] for p in u["expected"]):
        raise ValueError("Reconcile existing output before registering the draft")
    verify(cpu)
    dump(dest / "workstation_cpu.json", cpu)
    gpu = build("workstation_gpu", packet, bundle, 2, dest, draft=True)
    if gpu["units"]:
        raise ValueError("Workstation GPU hold was lost")
    verify(gpu)
    dump(dest / "workstation_gpu.json", gpu)
    print("Prepared and verified carry preparation, transfer and the TP75 agreement check. GPU queue empty. Draft only.")


if __name__ == "__main__":
    main()
