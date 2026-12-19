"""Bind and arm a fresh Round 40 slice; one immutable queue per host lane and block."""

import hashlib
import json
import os
import subprocess
import sys
import tarfile
import time
from pathlib import Path

import w39_register as reg
from w39_leg40 import BUNDLE_PIN, PACKET, PACKET_PIN, plan, shafile
from w39_lock import BLOCK_SECONDS, END, check

LANES = {
    "workstation_cpu": ["selftests", "TP114-a"],
    "spark_cpu": ["selftests", "TP115-events", "TP115-stories", "TP116"],
    "spark_gpu": ["Q60", "Q57", "Q53", "Q54", "Q58"],
    "workstation_gpu": ["G29", "G36", "G30", "G33", "G35"],
}
REFERENCE = {
    "TP120-reader-roster": ["leg40/inputs/filler-order.json", "jobs/G24/done.json",
                           "jobs/G33/roster-prefix.json", "jobs/G35/roster-prefix.json"],
    "TP128-lookahead": [
        "cards/TP75-blog-agreement/table.json",
        "cards/TP75-blog-agreement/aligned.npz",
        "../rapid-20261127/Q31-registration.json",
        "../rapid-20261127/Q31-inputs-a/receipt.json",
        "../week-20261122/Q20-transfer.json",
    ],
    "TP134-stories": [
        "cards/TP115-stories/result.json",
        "cards/TP116/result.json",
        "copies/key-timing.json",
        "copies/carry/manifest.json",
        "jobs/Q43/done.json",
        "jobs/G20/done.json",
    ],
    "TP134-reverse": [
        "cards/TP115-events/result.json",
        "cards/TP116/result.json",
        "copies/key-timing.json",
        "copies/carry/manifest.json",
    ],
    "TP123-retell": [
        "cards/TP123-retold-intake/result.json",
        "../day-20261128/archive-b/jobs/Q30/receipt.json",
        "../week-20261122/registration.json",
    ],
    "TP129-partner": [
        "leg40/inputs/Q62-source/done.json",
        "leg40/inputs/q62-turns.json",
        "cards/TP129-binding/result.json",
    ],
    "TP127-awards": ["cards/TP127-intake/result.json"],
    "TP127-prior": ["cards/TP127-intake/result.json", "cards/TP127-awards/result.json"],
    "Q56": [
        "cards/TP127-prior/result.json",
        "leg40/inputs/tp127-blind.json",
        "leg40/inputs/tp127-blind.jsonl.gz",
    ],
    "G32": [
        "cards/TP127-prior/result.json",
        "leg40/inputs/tp127-blind.json",
        "leg40/inputs/tp127-blind.jsonl.gz",
    ],
    "TP123-timing": [
        "cards/TP123-bridge/result.json",
        "copies/key-timing.json",
        "copies/carry/manifest.json",
        "copies/real-world-worry-waves.json",
        "jobs/Q53/done.json",
        "jobs/G29/done.json",
        "jobs/Q37/real-world-worry-waves/done.json",
        "jobs/Q39/real-world-worry-waves/done.json",
    ],
    "TP125-chat-loss": [
        "copies/carry/manifest.json",
        "jobs/Q42/ed/done.json",
        "jobs/G19/ed/done.json",
    ],
    "TP125-chat-acceptance": [
        "copies/carry/manifest.json",
        "../nine-channel/tp28-a/receipt.json",
        "../week-20261122/TP58-candidate-b/payload/models/tags.npz",
    ],
    "TP115-events": [
        "cards/TP100-events/result.json",
        "cards/TP110-TP100-agreed/result.json",
        "copies/key-timing.json",
        "copies/carry/manifest.json",
    ],
    "TP115-stories": [
        "cards/TP100-stories/result.json",
        "cards/TP110-TP100-stories-agreed/result.json",
        "copies/key-timing.json",
        "copies/carry/manifest.json",
    ],
    "TP116": ["copies/key-timing.json", "copies/carry/manifest.json"],
    "TP126-source": [
        "copies/TP108/inputs.json",
        "../day-20261128/archive-b/jobs/Q33/receipt.json",
    ],
    "TP126": ["copies/TP108/inputs.json", "cards/TP108a-observed/result.json"],
    "Q61": [
        "copies/TP108/inputs.json",
        "../day-20261128/archive-b/jobs/Q33/receipt.json",
    ],
    "Q62": ["leg40/inputs/q62-turns.json", "leg40/inputs/q62-turns.jsonl.gz"],
    "TP123-bridge": [
        "copies/key-timing.json",
        "copies/real-world-worry-waves.json",
        "jobs/Q53/done.json",
        "jobs/G29/done.json",
    ],
    "TP114-b-events": [
        "jobs/Q60/done.json",
        "jobs/Q60/top50.json",
        "copies/key-timing.json",
        "copies/carry/manifest.json",
    ],
    "TP114-b-stories": [
        "jobs/Q60/done.json",
        "jobs/Q60/top50.json",
        "jobs/Q43/done.json",
        "copies/key-timing.json",
        "copies/carry/manifest.json",
    ],
    "Q53": ["copies/real-world-worry-waves.json"],
    "G29": ["copies/real-world-worry-waves.json"],
    "Q60": ["bundle40/ops/op_keys_carry.py"],
    "Q57": ["jobs/Q45/done.json", "copies/blog-order.json"],
    "Q58": ["jobs/Q45/done.json", "copies/blog-order.json"],
}
CONF = reg.WEEK / "blocks/11/spark.conf"


def source_receipts(name):
    paths = list(REFERENCE.get(name, []))
    if name == "TP128-blog-plain":
        paths.extend([*source_receipts("TP128-blog-intake"), "cards/TP128-blog-intake/result.json",
                      "leg40/inputs/TP105b-workstation-date-parity.lsb", "../rapid-20261127/TP61-vectors-b/receipt.json",
                      "copies/carry/manifest.json"])
    if name == "TP128-blog-intake":
        paths.extend(["../week-20261122/Q24-return-20261127-a/receipt.json",
                      "../rapid-20261127/Q24b-return-cutoff/receipt.json",
                      "../week-20261122/jobs/Q24b/failed.json",
                      "../week-20261122/jobs/Q24b/author-03522/from-0/B/protocol.json",
                      "../week-20261122/Q24-roster-a.jsonl.gz", "jobs/Q24b/done.json",
                      "copies/blog-order.json"])
    if name in ("TP132-tags-events", "TP132-tags-stories", "TP132-tags-reverse"):
        parent = name.replace("TP132", "TP131")
        paths.extend([*source_receipts(parent), f"cards/{parent}/result.json"])
    if name == "TP128-direct-spread":
        paths.extend(["sources/real-world-worry-waves.json", "cards/TP94f/result.json",
                      "cards/TP107a/result.json", "jobs/Q40/real-world-worry-waves/done.json",
                      "jobs/G21/real-world-worry-waves/done.json"])
    if name in ("TP131-story-halves", "TP132-story-atob", "TP132-story-btoa", "TP132-story-sketch"):
        paths.extend([*REFERENCE["TP134-stories"], "cards/TP134-stories/result.json",
                      "../day-20261128/archive-b/jobs/Q30/receipt.json"])
    if name in ("TP132-tag-halves-atob", "TP132-tag-halves-btoa"):
        paths.extend([*source_receipts("TP131-story-halves"), "cards/TP131-story-halves/result.json"])
    if name == "TP131-tags-stories":
        paths.extend([*REFERENCE["TP115-stories"],"cards/TP115-stories/result.json"])
    if name in ("TP132-matrix-reverse", "TP131-tags-reverse"):
        paths.extend(["copies/key-timing.json","copies/carry/manifest.json","leg40/verified/block-17/TP134-reverse.json"])
    if name in ("TP131-recall-timing", "TP132-recall-timing"):
        paths.extend(["copies/key-timing.json","copies/carry/manifest.json","leg40/verified/block-06/TP123-timing.json"])
    if name in ("TP131-tags-events", "TP132-sketch"):
        parent = "TP115-events" if name == "TP131-tags-events" else "TP116"
        paths.extend(["copies/key-timing.json", "copies/carry/manifest.json",
                      f"leg40/verified/block-01/{parent}.json"])
    if name == "upload-G32":
        paths.extend(REFERENCE["G32"])
    if name in ("TP127-primary", "TP127-followup"):
        paths.extend([*REFERENCE["Q56"], "leg40/inputs/tp127-pairs.jsonl.gz",
                      "jobs/Q56/done.json", "jobs/G32/done.json"])
    if name == "TP127-followup":
        paths.extend(["cards/TP127-intake/result.json", "../week-20261122/registration.json",
                      "../week-20261122/jobs/Q21/receipt.json"])
    if name == "TP132-matrix-events":
        paths.extend([*REFERENCE["TP115-events"], "cards/TP115-events/result.json"])
    if name == "TP132-matrix-stories":
        paths.extend([*REFERENCE["TP115-stories"], "cards/TP115-stories/result.json"])
    if name == "TP132-partner":
        paths.extend([*REFERENCE["TP129-partner"], "cards/TP129-partner/result.json"])
    if name == "TP131-topics":
        from w39_leg40_sensitivity import PARENTS

        paths.extend(
            f"leg40/verified/block-{b:02}/{p}.json" for p, b in PARENTS.items()
        )
    if name == "TP131-matrix":
        paths.extend(
            f"leg40/verified/block-01/{p}.json"
            for p in ("TP115-events", "TP115-stories", "TP116")
        )
    if name in ("TP120-first", "TP120-rotated") or name.startswith("TP120-timing-"):
        paths.extend(
            [
                "jobs/Q57/done.json",
                "jobs/Q57/opening-keys.json",
                "jobs/Q45/done.json",
                "jobs/G24/done.json",
                "copies/blog-order.json",
                "copies/carry/manifest.json",
                "cards/TP105-opening-count/result.json",
            ]
        )
    if name.startswith("TP120-timing-"):
        paths.extend(["cards/TP120-first/result.json", "jobs/Q58/roster-prefix.json", "jobs/Q58/B-r40_timing/protocol.json", "jobs/Q57/filler-order.json"])
    if name.startswith("TP120-timing-agreed-"):
        paths.extend(["leg40/inputs/TP120-reader-roster/codes.npy", "leg40/inputs/TP120-reader-roster/result.json"])
        if name.endswith("-rotated"):
            paths.extend(["cards/" + name.removesuffix("-rotated") + "/result.json",
                          "leg40/inputs/TP120-block29-rotation-checkpoints.json"])
    if name == "TP132-competence":
        paths.extend(["cards/TP121/competence-direction.npz", "cards/TP121/result.json"])
    if name in ("TP121","TP132-competence"):
        paths.extend(
            [
                "cards/TP107b/result.json",
                "jobs/Q37/foundational-need-support/done.json",
                "copies/events.json",
                "copies/carry/manifest.json",
            ]
        )
    if name.startswith("TP122-"):
        source = (
            "foundational-need-support"
            if name.endswith("-support")
            else "real-world-worry-waves"
        )
        earlier = (
            ("TP109-support-items", "TP109-support-balances")
            if name.endswith("-support")
            else (
                "TP109-waves-scales",
                "TP109-wave-concern-items",
                "TP109-wave-event-impact",
            )
        )
        paths.extend(
            [
                "jobs/Q37/" + source + "/done.json",
                *["cards/" + c + "/result.json" for c in earlier],
            ]
        )
    if name.startswith(("TP117-", "TP118-", "TP119-", "TP133-")):
        source = {
            "waves": "real-world-worry-waves",
            "support": "foundational-need-support",
            "coso": "cosowell-release-2",
        }[name.split("-")[1]]
        paths.extend(
            [
                "sources/" + source + ".json",
                "jobs/Q37/" + source + "/done.json",
                "cards/TP109-waves-scales/result.json",
                "jobs/Q37/real-world-worry-waves/done.json",
            ]
        )
        if name.startswith("TP133-"):
            suffix = name.split("-")[1]
            parent = ("TP117-" if suffix == "coso" else "TP118-") + suffix
            paths.append(f"cards/{parent}/result.json")
        if name.startswith(("TP118-", "TP133-")):
            paths.extend(
                ["jobs/" + job + "/" + source + "/done.json" for job in ("Q39", "G18")]
            )
    return sorted(set(paths))


def remote(source):
    run = subprocess.run(
        ["ssh", "-F", str(CONF), "spark", "python3", "-B", "-"],
        input=source.encode(),
        capture_output=True,
        check=False,
    )
    if run.returncode:
        raise RuntimeError(run.stderr.decode(errors="replace")[-2400:])
    return json.loads(run.stdout)


def dump(path, value):
    data = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError("Immutable binding already present: " + path.name)
    else:
        with path.open("xb") as f:
            f.write(data)


def output(n):
    if n.startswith("upload-"):
        return "copies/" + n.removeprefix("upload-") + "-uploaded.json"
    if n == "selftests":
        return "leg40/selftests/result.json"
    if n == "TP114-a":
        return "cards/TP114/part-a.json"
    return (
        ("cards/" + n + "/result.json")
        if n.startswith("TP")
        else "jobs/" + n + "/done.json"
    )


def make(number, lanes):
    w = reg.WEEK
    check(w)
    if (
        shafile(reg.ROOT / PACKET) != PACKET_PIN
        or shafile(reg.ROOT / "docs/exchange/PREFLIGHT_2026-12-03.zip") != BUNDLE_PIN
    ):
        raise ValueError("Packet or zip does not match the registered originals")
    git = ["git", "-C", str(reg.ROOT)]
    revision = subprocess.check_output(
        git + ["log", "-1", "--format=%H", "--", PACKET], text=True
    ).strip()
    if (
        hashlib.sha256(
            subprocess.check_output(git + ["show", revision + ":" + PACKET])
        ).hexdigest()
        != PACKET_PIN
    ):
        raise ValueError("Registration commit differs")
    block = w / f"leg40/blocks/{number:02d}"
    public = reg.ROOT / f"docs/exchange/r40/block-{number:02d}"
    if (block / "armed.json").exists():
        raise ValueError("Previously armed block")
    block.mkdir(parents=True, exist_ok=True)
    public.mkdir(parents=True, exist_ok=True)
    hosts = sorted({k.split("_")[0] for k in lanes})
    extra = ()
    if {"TP123-retell", "TP127-followup"}.intersection(lanes.get("spark_cpu", [])):
        extra = (
            "day_story_openness",
            "day_story_order",
            "day_open_stats",
            "day_order_math",
        )
    queue_paths = [public / (lane + ".json") for lane in lanes]
    if all((block / file.name).is_file() for file in queue_paths):
        # Keep a previously prepared queue reproducible when work on another lane has advanced.
        def registered(file):
            path = file.relative_to(reg.ROOT).as_posix()
            data = file.read_bytes()
            if subprocess.check_output(git + ["ls-tree", "HEAD", "--", path]):
                if subprocess.check_output(git + ["show", "HEAD:" + path]) != data:
                    raise ValueError("Prepared file differs from committed registration: " + path)
            return data

        for file in queue_paths:
            if registered(file) != (block / file.name).read_bytes():
                raise ValueError("Public and private prepared queues differ")
        for host in hosts:
            file = public / (host + "-code.json")
            pins = json.loads(registered(file))
            frozen = w / reg.snapshot_name(400 + number, host, pins, True)
            for lane in lanes:
                if lane.startswith(host + "_") and Path(json.loads((block / (lane + ".json")).read_bytes())["cwd"]).name != frozen.name:
                    raise ValueError("Queue does not bind the prepared snapshot")
            if json.loads((frozen / "code.json").read_bytes()) != pins:
                raise ValueError("Private prepared snapshot differs")
            members = {p.relative_to(frozen).as_posix() for p in frozen.rglob("*") if p.is_file()}
            if members != set(pins) | {"code.json"}:
                raise ValueError("Prepared snapshot membership differs")
            for member, digest in pins.items():
                if shafile(frozen / member) != digest:
                    raise ValueError("Prepared source differs: " + member)
    else:
        reg.freeze(400 + number, public, hosts=hosts, draft=True, extra_scripts=extra)
    paths = sorted(
        {
            p
            for l, ns in lanes.items()
            if l.startswith("spark")
            for n in ns
            for p in source_receipts(n)
        }
    )
    remote_pins = (
        remote(
            "import hashlib,json\nfrom pathlib import Path\nw=Path("
            + repr(reg.REMOTE)
            + ")\npaths="
            + repr(paths)
            + "\nprint(json.dumps({p:hashlib.sha256((w/p).read_bytes()).hexdigest() for p in paths}))"
        )
        if paths
        else {}
    )
    queues = {}
    for lane, names in lanes.items():
        host = lane.split("_")[0]
        base = reg.REMOTE if host == "spark" else w.as_posix()
        units = []
        for name in names:
            refs = source_receipts(name)
            bindings = {
                base + "/" + p: remote_pins[p] if host == "spark" else shafile(w / p)
                for p in refs
            }
            if name == "upload-TP125-counts":
                from w39_leg40_forum import GO_INTAKE

                if host != "workstation":
                    raise ValueError("TP125 uses the held workstation corpus")
                local = w.parent / "readers/data/go-emotions/intake.json"
                if shafile(local) != GO_INTAKE:
                    raise ValueError("Published forum intake differs")
                bindings[local.as_posix()] = GO_INTAKE
            needs = []
            if name == "TP127-followup":
                needs.append("cards/TP127-primary/result.json")
            if name == "Q61":
                needs.append("cards/TP126-source/result.json")
            if name == "TP126":
                needs.append("jobs/Q61/done.json")
            if name in ("TP123-retold-intake", "TP127-intake"):
                from w39_leg40_sources import RELEASES, STAGE

                folder = STAGE / RELEASES[name]
                marker = (folder / "STAGED.json").as_posix()
                marker_sha = remote(
                    "import hashlib,json\nfrom pathlib import Path\nprint(json.dumps(hashlib.sha256(Path("
                    + repr(marker)
                    + ").read_bytes()).hexdigest()))"
                )
                bindings[marker] = marker_sha
            if name.startswith("upload-") and name != "upload-TP125-counts":
                job = name.removeprefix("upload-").split("-")[0]
                needs.append("jobs/" + job + "/done.json")
            if name == "TP116-blind":
                needs.append("copies/G36-profile.json")
            if name == "TP125-forum":
                needs.append("copies/TP125-counts.json")
            if name == "TP124-gate":
                needs.extend(["jobs/Q54/done.json", "jobs/G30/done.json"])
            if name == "TP120-rotated":
                needs.append("cards/TP120-first/result.json")
            if name.startswith("TP120-timing-") and name.endswith("-rotated"):
                needs.append("cards/" + name.removesuffix("-rotated") + "/result.json")
            if name in ("Q55", "G31", "Q59", "G34"):
                needs.append("cards/TP124-gate/result.json")
            if name in ("G29", "G36", "G30"):
                needs = ["cards/TP114/part-a.json"] if number == 1 else []
            if name in ("G33", "G35"):
                needs = ["leg40/inputs/filler-order.json"]
                order = w / needs[0]
                if order.is_file():
                    metadata = json.loads(order.read_bytes())
                    ordered_ids = order.parent / metadata["file"]
                    if shafile(ordered_ids) != metadata["pin"]:
                        raise ValueError("Workstation filler order changed")
                    for path in (order, ordered_ids, w / "jobs/G24/done.json"):
                        bindings[path.as_posix()] = shafile(path)
                milestone = w / "jobs/G33/roster-prefix.json"
                if milestone.is_file():
                    bindings[milestone.as_posix()] = shafile(milestone)
            if name == "Q58":
                needs = ["jobs/Q57/filler-order.json"]
            if name.startswith("TP") and name != "TP114-a":
                needs.append("leg40/selftests/result.json")
            if name == "TP114-a":
                for p in (
                    "block-06/results/TP100-events.json",
                    "block-07/results/TP100-stories.json",
                    "block-08/results/TP110-TP100-agreed.json",
                    "block-07/results/TP113-TP100-tags-in.json",
                    "block-11/results/TP110-TP100-stories-agreed.json",
                    "block-11/results/TP113-TP100-stories-tags-in.json",
                ):
                    f = reg.ROOT / "docs/exchange/r39" / p
                    bindings[f.as_posix()] = shafile(f)
            if name == "G36":
                bindings[(reg.ROOT / PACKET).as_posix()] = PACKET_PIN
            units.append((name, output(name), needs, bindings))
        q = plan(lane, number, public, units)
        queues[lane] = q
        dump(public / (lane + ".json"), q)
        dump(block / (lane + ".json"), q)
    return block, public, queues, revision


def start(number, lanes):
    block, public, queues, revision = make(number, lanes)
    return launch(number, lanes, block, public, queues, revision, "leg40")


def launch(number, lanes, block, public, queues, revision, series):
    w = reg.WEEK
    check(w)
    if "workstation_gpu" in queues and (w / "workstation-gpu-hold.json").exists():
        from w39_week42_r45_permit import released
        jobs = [u["id"] for u in queues["workstation_gpu"]["units"]]
        if revision == "abe1d20e55f4d46c064bac7b5ce01db9f53f1104":
            from w39_dec18b_gpu import permit
            permit(w, block/"workstation_gpu", queues["workstation_gpu"])
        elif revision == "7b6d4b3ae52987f0a189e5bd33649547f5cf16dc":
            from w39_dec19c_gpu import permit as campaign_permit
            campaign_permit(w, block/"workstation_gpu", queues["workstation_gpu"])
        elif jobs != ["G66","G67"] or not released(w, block/"workstation_gpu", jobs[0]):
            raise ValueError("Owner workstation GPU reservation active")
    # Every lane must finish its previous dispatcher before taking another queue.
    for p in (p for root in ("leg40/blocks", "week41/blocks", "week42/blocks") for p in (w / root).glob("*/workstation_*/owner.json")):
        if p.parent.name in lanes and not (p.parent / "runner-exit.json").exists():
            raise ValueError("Earlier local dispatcher still owns " + p.parent.name)
    remote_lanes = [k for k in queues if k.startswith("spark")]
    remote_block = reg.REMOTE + f"/{series}/blocks/{number:02d}"
    if remote_lanes:
        code = Path(queues[remote_lanes[0]]["cwd"]).name
        archive = block / (code + ".tgz")
        with tarfile.open(archive, "w:gz") as tar:
            for p in sorted((w / code).rglob("*")):
                if p.is_file():
                    tar.add(p, arcname=p.relative_to(w).as_posix(), recursive=False)
            for k in remote_lanes:
                p = block / (k + ".json")
                tar.add(p, arcname=p.relative_to(w).as_posix(), recursive=False)
        stamp = shafile(archive)
        dest = reg.REMOTE + "/leg40/intake/" + stamp + ".tgz"
        subprocess.run(
            ["scp", "-q", "-F", str(CONF), str(archive), "spark:" + dest], check=True
        )
        remote(
            "import hashlib,json,shutil,tarfile,time\nfrom pathlib import Path\nw=Path("
            + repr(reg.REMOTE)
            + ");code="
            + repr(code)
            + ";allowed="
            + repr([f"{series}/blocks/{number:02d}/{k}.json" for k in remote_lanes])
            + "\np=Path("
            + repr(dest)
            + "); assert hashlib.sha256(p.read_bytes()).hexdigest()=="
            + repr(stamp)
            + """
assert shutil.disk_usage(w).free>20*2**30 and not any((w/n).exists() for n in ['STOP','SAFETY_STOP'])
for owner in (o for root in ('leg40/blocks','week41/blocks','week42/blocks') for o in (w/root).glob('*/spark_*/owner.json')):
    if owner.parent.name+'.json' in [Path(a).name for a in allowed]:
        assert (owner.parent/'runner-exit.json').exists(), 'Earlier Spark dispatcher still active'
with tarfile.open(p) as tar:
    for m in tar.getmembers():
        target=(w/m.name).resolve()
        assert m.isfile() and target.is_relative_to(w.resolve()) and (m.name.startswith(code+'/') or m.name in allowed)
        data=tar.extractfile(m).read()
        if target.exists(): assert target.read_bytes()==data
        else:
            target.parent.mkdir(exist_ok=True,parents=True)
            with target.open('xb') as f: f.write(data)
print(json.dumps(True))
"""
        )
    now = int(time.time())
    arm = {
        "block": number,
        "armed_unix": now,
        "block_end_unix": now + BLOCK_SECONDS,
        "registeredCommit": revision,
        "deadline_unix": END,
        "queues": {k: shafile(block / (k + ".json")) for k in queues},
    }
    dump(block / "armed.json", arm)
    dump(public / "armed.json", arm)
    pids = {}
    if remote_lanes:
        pids.update(
            remote(
                "import json,os,subprocess,hashlib\nfrom pathlib import Path\nb=Path("
                + repr(remote_block)
                + "); a="
                + repr(arm)
                + "; lanes="
                + repr(remote_lanes)
                + """
with (b/'armed.json').open('x') as out: json.dump(a,out)
pids={}
for k in lanes:
    q=b/(k+'.json')
    assert hashlib.sha256(q.read_bytes()).hexdigest()==a['queues'][k]
    plan=json.loads(q.read_bytes())
    env={**os.environ,**plan['environment'],**{s:'1' for s in ('OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','OPENBLAS_NUM_THREADS')}}
    with (b/(k+'-launch.log')).open('xb') as log:
        p=subprocess.Popen(['nice','-n','10','/home/agent/venvs/engine/bin/python','-B','scripts/w39_runner.py',str(q),str(b/'armed.json')],cwd=plan['cwd'],env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
    pids[k]=p.pid
print(json.dumps(pids))
"""
            )
        )
    for k, q in queues.items():
        if not k.startswith("workstation"):
            continue
        env = {
            **os.environ,
            **q["environment"],
            "W39_SPARK_SSH_CONFIG": str(CONF),
            **{
                s: "1"
                for s in (
                    "OMP_NUM_THREADS",
                    "MKL_NUM_THREADS",
                    "NUMEXPR_NUM_THREADS",
                    "OPENBLAS_NUM_THREADS",
                )
            },
        }
        with (block / (k + "-launch.log")).open("xb") as log:
            proc = subprocess.Popen(
                [
                    str(reg.ROOT / ".local/readers-venv/Scripts/python.exe"),
                    "-B",
                    "scripts/w39_runner.py",
                    str(block / (k + ".json")),
                    str(block / "armed.json"),
                ],
                cwd=q["cwd"],
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NO_WINDOW
                | subprocess.BELOW_NORMAL_PRIORITY_CLASS
                | subprocess.CREATE_NEW_PROCESS_GROUP,
            )
        pids[k] = proc.pid
    dump(block / "launch.json", {"arm": arm, "launcherPids": pids})
    print(json.dumps({"block": number, "arm": now, "pids": pids}))


if __name__ == "__main__":
    number = int(sys.argv[1])
    slice_ = (
        LANES
        if number == 1 and len(sys.argv) == 2
        else json.loads(Path(sys.argv[2]).read_bytes())
    )
    start(number, slice_)
