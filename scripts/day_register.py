"""Freeze a machine-specific job registration from committed source bytes."""

import json
import subprocess
import sys
from pathlib import Path

import rapid_marks
import word_table_lane as lane

ROOT = Path(".local/day-20261128")
OLD = Path(".local/rapid-20261127")
PROTOCOL = Path("docs/exchange/result-sheets/R38-need-protocol.json")
PACKET = Path("TOMPATHY_0.3_ENGINE_ONE_DAY_PACKET_2026-11-28.md")


def protocol():
    return {kind: rapid_marks.protocol(kind) for kind in ("need", "need2", "need3")}


def freeze(machine, late=False, archive=False, retry=False):
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    root = ROOT / "archive" if archive else ROOT / "late" if late else ROOT
    if retry:
        root = ROOT / "archive-b"
    folder = root / "code" / commit
    folder.mkdir(parents=True, exist_ok=True)
    names = [
        "day_gpu",
        "day_need",
        "rapid_gpu",
        "rapid_marks",
        "word_table_lane",
        "spark-reader-job",
    ]
    if machine == "workstation":
        names.extend(
            ["day_resume", "rapid_windows_follow", "rapid_sentences", "rapid_blog_gpu"]
        )
    if archive:
        names.extend(["day_archive_jobs", "week_spark"])
    sources = {n + ".py": "scripts/" + n + ".py" for n in names}
    if machine == "workstation" or archive:
        sources["tp31_teacher.py"] = (
            "engine/tompathy_engine/eval/readers/tp31_teacher.py"
        )
    pins = {}
    for name, path in sources.items():
        data = subprocess.check_output(["git", "show", commit + ":" + path])
        dest = folder / name
        if dest.exists() and dest.read_bytes() != data:
            raise ValueError("Existing snapshot differs")
        if not dest.exists():
            dest.write_bytes(data)
        pins[name] = lane.pin(dest)
    if lane.read(PROTOCOL) != protocol():
        raise ValueError("Filed protocol differs")
    cfg = {
        "commit": commit,
        "code": pins,
        "packetPin": lane.pin(PACKET),
        "prompts": protocol(),
        "inputs": lane.pin(OLD / "inputs/inputs.json"),
        "cutoffUnix": 1795968000,
        "sampling": "SHA-256 ascending Q36:23: plus ID, within corpus; Q36:reword:23: plus ID over the sample",
        "machine": machine,
    }
    if machine == "workstation":
        cfg["originals"] = {}
        for job in ("G12", "G14", "G13-Q29", "G13-Q31"):
            out = OLD / "jobs" / job
            owner = lane.read(out / "owner.json")
            cfg["originals"][job] = {
                k: lane.pin(out / k)
                for k in ("owner.json", "released.json", "failed.json")
            }
            cfg["originals"][job]["registration"] = owner["registration"]
            cfg["originals"][job]["protocol"] = lane.pin(
                out / ("sentence" if job == "G13-Q31" else "W") / "protocol.json"
            )
            if job == "G13-Q29":
                cfg["originals"][job]["forumSentences"] = lane.read(
                    OLD / "Q29-inputs/manifest.json"
                )["counts"]["go"]["sentences"]
    if late:
        cfg["predecessor"] = {
            "name": "G14r",
            "registration": lane.pin(ROOT / "workstation.json"),
        }
    if archive:
        from day_archive_jobs import FILES
        from rapid_head_check import bound

        prior = lane.read(
            bound(
                OLD / "Q31-registration.json",
                "6aa593aedf27e353db6751c652a166e0a76955e89185708866f45e0e51e31096",
            )
        )
        cfg.update(
            {k: prior[k] for k in ("weekRegistration", "pridePin", "q21ReceiptPin")}
        )
        cfg["storyPrompts"] = {k: prior["prompts"][k] for k in ("loss", "sentence")}
        cfg["archives"] = FILES
        cfg["predecessor"] = {
            "name": "Q36",
            "registration": lane.pin(ROOT / "spark.json"),
        }
    if retry:
        cfg["firstAttempt"] = {
            "registration": "aea3ca1e07a0b0962b764f70b1b8c7a6b7f9a317137e4e9d8c09bed4ba9f82d1",
            "failed": "9ba34c2fe1a18f495d0fcf45fcce62d4726fe0328608e7ba0a5135342f8a2793",
            "released": "991f1e42de793c1e27326959c77296367c9e23049b8171c67db135c914ea6c5b",
            "owner": "6a5fde51647558a1497f2fcee3489c850c7cd1ede2be3718834def6d46646257",
        }
    dest = root / (machine + ".json")
    if dest.exists() and lane.read(dest) != cfg:
        raise ValueError("Registration path already belongs to a different snapshot")
    if not dest.exists():
        lane.write(dest, cfg)
    print(commit, lane.pin(dest))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "protocol":
        data = json.dumps(protocol(), ensure_ascii=False, indent=2) + "\n"
        if PROTOCOL.exists() and PROTOCOL.read_text(encoding="utf8") != data:
            raise ValueError("Existing protocol differs")
        PROTOCOL.write_text(data, encoding="utf8", newline="\n")
    elif mode in {"spark", "workstation"}:
        freeze(mode)
    elif mode == "late":
        freeze("workstation", late=True)
    elif mode == "archive":
        freeze("spark", archive=True)
    elif mode == "archive-b":
        freeze("spark", archive=True, retry=True)
    else:
        sys.exit("Expected protocol, spark or workstation")
