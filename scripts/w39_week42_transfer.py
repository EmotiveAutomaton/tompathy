"""Return only the explicitly approved compact panels to the other study host."""

import json
import subprocess
import sys
from pathlib import Path

import word_table_lane as lane
from w39_leg40_block import CONF
from w39_register import REMOTE, WEEK
from w39_week42_delivery import appraisal_slice, codes, put


def spark(source):
    result = subprocess.run(
        [
            "ssh",
            "-F",
            str(CONF),
            "spark",
            "/home/agent/venvs/engine/bin/python",
            "-B",
            "-",
        ],
        input=source.encode(),
        capture_output=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors="replace")[-1400:])
    return json.loads(result.stdout)


def download_roster(name, expected):
    """T3 sends only a roster of opaque text IDs and its aggregate manifest."""
    import gzip

    from w39_leg40_gpu import hash_ids
    from w39_week42_rosters import transferred

    counts = {"forum": 26282, "talk-sample": 6000, "talk-full": 190368}
    if counts.get(name) != expected or name not in counts:
        raise ValueError("Unregistered roster")
    target = WEEK / "week42/inputs"
    target.mkdir(parents=True, exist_ok=True)
    root = REMOTE + "/week42/rosters/" + name
    # Validate the exact deliverable on the sender before copying any bytes.
    manifest = spark(
        "import gzip,hashlib,json,re\nfrom pathlib import Path\n"
        + f"p=Path({root!r}+'.jsonl.gz');m=json.loads(Path({root!r}+'.json').read_bytes())\n"
        + "assert set(m)=={'rows','sha256','scope','orderPin'} and m['scope']=='T3'\n"
        + f"assert m['rows']=={expected} and hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256']\n"
        + "with gzip.open(p,'rt',encoding='utf8') as f: rows=list(map(json.loads,f))\n"
        + "assert all(set(r)=={'id'} and re.fullmatch('[0-9a-f]{64}',r['id']) for r in rows)\n"
        + "ids=[r['id'] for r in rows];assert len(set(ids))==len(ids)==m['rows']\n"
        + "assert hashlib.sha256('\\n'.join(ids).encode()).hexdigest()==m['orderPin'];print(json.dumps(m))"
    )
    path = target / (name + ".jsonl.gz")
    if not path.exists():
        tmp = target / (name + ".transfer-partial")
        subprocess.run(
            ["scp", "-q", "-F", str(CONF), "spark:" + root + ".jsonl.gz", str(tmp)],
            check=True,
        )
        if lane.pin(tmp) != manifest["sha256"]:
            raise ValueError("T3 receiver checksum differs")
        with gzip.open(tmp, "rt", encoding="utf8") as stream:
            ids = [r["id"] for r in map(json.loads, stream)]
        if hash_ids(ids) != manifest["orderPin"]:
            raise ValueError("T3 receiver order differs")
        tmp.replace(path)
    if lane.pin(path) != manifest["sha256"]:
        raise ValueError("Existing roster checksum differs")
    meta = target / (name + ".json")
    if meta.exists() and lane.read(meta) != manifest:
        raise ValueError("Existing roster refers to another set")
    lane.write(meta, manifest)
    return len(transferred(WEEK, name))


def transfer(job, plan):
    names = {
        "G45": ("week41/inputs/paired-need-codes/G45", ("codes.bin", "manifest.json")),
        "Q75": ("week41/inputs/paired-need-codes/Q75", ("codes.bin", "manifest.json")),
        "Q45": ("week41/inputs", ("q45-need-only.u8", "q45-need-only.json")),
        "Q78": ("week42/inputs/pilot/Q78", ("codes.jsonl", "manifest.json")),
        "G48": ("week42/inputs/pilot/G48", ("codes.jsonl", "manifest.json")),
    }
    for historical in ("Q41-support", "Q41-waves"):
        names[historical] = (
            "week42/inputs/appraisals/" + historical,
            ("codes.jsonl", "manifest.json"),
        )
    for roster in ("people-support", "people-waves", "people-agree-coso"):
        names[roster] = (
            "week42/inputs/rosters/" + roster,
            ("roster.jsonl", "manifest.json"),
        )
    args = job.split(":")
    if len(args) == 3:
        name, start, stop = args[0], int(args[1]), int(args[2])
        allowed = {
            "Q79",
            "Q80",
            "Q81",
            "Q82",
            "Q83",
            "Q85",
            "G60",
            *("G" + str(i) for i in range(49, 59)),
        }
        if name not in allowed or not 0 <= start < stop:
            raise ValueError("Unregistered T1 range")
        root, files = (
            f"week42/inputs/appraisals/{name}/{start}-{stop}",
            ("codes.jsonl", "manifest.json"),
        )
    else:
        root, files = names[job]
    expected = {root + "/" + name for name in files}
    remote_path = plan["environment"]["PYTHONPATH"].split(":")
    boot = (
        "import os,sys,json,hashlib\nfrom pathlib import Path\nos.umask(0o077)\nsys.path[:0]="
        + repr(remote_path)
        + "\nw=Path("
        + repr(REMOTE)
        + ")\n"
    )
    upload = job.startswith("G")
    if upload:
        from w39_lock import check

        hashes = (
            appraisal_slice(WEEK, name, start, stop, lambda: check(WEEK))
            if len(args) == 3
            else codes(WEEK, job, lambda: check(WEEK))
        )
    else:
        entry = (
            Path(__file__)
            .with_name("w39_week42_delivery.py")
            .read_text(encoding="utf8")
        )
        hashes = spark(boot + f"sys.argv=['codes',str(w),{job!r}]\n" + entry)
    if set(hashes) != expected:
        raise ValueError("Panel contains files outside its authorization")
    for rel, sha in hashes.items():
        p = WEEK / rel
        remote_file = REMOTE + "/" + rel
        if upload:
            exists = spark(
                boot
                + f"p=w/{rel!r};p.parent.mkdir(parents=True,exist_ok=True,mode=0o700);"
                + "print(json.dumps(hashlib.file_digest(p.open('rb'),'sha256').hexdigest() if p.exists() else None))"
            )
            if exists:
                if exists != sha:
                    raise ValueError("Conflicting saved Spark panel")
                continue
            tmp = remote_file + ".transfer-partial"
            subprocess.run(
                ["scp", "-q", "-F", str(CONF), str(p), "spark:" + tmp], check=True
            )
            saved = spark(
                boot
                + f"p=Path({tmp!r});dest=w/{rel!r};assert hashlib.file_digest(p.open('rb'),'sha256').hexdigest()=={sha!r};"
                + "p.chmod(0o600);os.link(p,dest);p.unlink();print(json.dumps(hashlib.file_digest(dest.open('rb'),'sha256').hexdigest()))"
            )
            if saved != sha:
                raise ValueError("Spark panel hash differs")
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            if not p.exists():
                tmp = p.with_suffix(".transfer-partial")
                subprocess.run(
                    ["scp", "-q", "-F", str(CONF), "spark:" + remote_file, str(tmp)],
                    check=True,
                )
                if lane.pin(tmp) != sha:
                    raise ValueError("Downloaded panel hash differs")
                tmp.replace(p)
            if lane.pin(p) != sha:
                raise ValueError("Existing workstation panel differs")
    if job in ("G45", "Q75"):
        # Original receiver verifies codes, categories, coverage and the registered job receipt.
        if upload:
            spark(
                boot
                + f"p=w/{root!r};import word_table_lane as lane\nfrom w39_week41_paired_needs import delivered\n"
                + "data=json.dumps({'verifiedManifestPin':lane.pin(p/'manifest.json')},sort_keys=True).encode();"
                + "f=p/'delivery.json'\nif f.exists():assert f.read_bytes()==data\nelse:f.write_bytes(data)\n"
                + f"print(json.dumps(delivered(w,{job!r})[1]['rows']))"
            )
        else:
            from w39_week41_paired_needs import delivered

            p = WEEK / root
            put(
                p / "delivery.json",
                json.dumps(
                    {"verifiedManifestPin": lane.pin(p / "manifest.json")},
                    sort_keys=True,
                ).encode(),
            )
            delivered(WEEK, job)
    return hashes


if __name__ == "__main__":
    # Block 02 froze the source selectors used for Q79 and Q80.
    plan = lane.read(WEEK / "week42/blocks/02/spark_gpu.json")
    for job in sys.argv[1:]:
        if job in ("forum", "talk-sample", "talk-full"):
            print(
                job,
                download_roster(
                    job, {"forum": 26282, "talk-sample": 6000, "talk-full": 190368}[job]
                ),
            )
        else:
            print(job, json.dumps(transfer(job, plan)))
