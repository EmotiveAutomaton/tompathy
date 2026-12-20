"""NS1.2 descriptive transfer rows. Rebuild solely from the released CPU aggregates."""

import json
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from w39_dec19c import PACKET, PIN, PUBLIC, REG
from w39_dec19c_ns1 import accept, meta, sha

LEAF = Path("docs/exchange/NS1/T/dec19c/03-transfer")
BASE = Path(PUBLIC) / "block-198"
REPORT = Path("docs/exchange/r48/R42-TP225-transport.md")
RESULT = BASE / "results/TP225-transport.json"
OP = "scripts/w39_dec19c_transport.py"
INDEX = """# ToMpathy · transferring four directions between two archives

[Ghost](to-G.jsonl) · [Sounding Line](to-S.jsonl) · [Source table](../../../../r48/R42-TP225-transport.md) · [Manifest](manifest.json)

Can an archive use four directions learned on the other one? With the target training mean restored, imported PCA explained 20.64% of development variation in Crowd-enVENT against 26.88% for local directions. In ISEAR the comparison was 19.97% against 26.43%. Both files carry the same two measurements for separate uses. Count each measurement once.

Each row averages five overlapping development fits to masked layer-four content means. Five is a fit count. There is no independent participant denominator or sampling interval for that average. This is a descriptive comparison of stored vectors. It cannot establish shared categories, predict behavior or justify an intervention. The outer groups stayed sealed. The cost covers the 1,125-pair source study in both directions and must be counted only once. No receipt or independent replication by either recipient is assumed.
"""


def expected():
    inv = BASE / "workstation-code.json"
    plan = BASE / "workstation_cpu-plan.json"

    def read(p):
        return json.loads(p.read_bytes())

    info, record = read(plan), read(RESULT)
    assert sha(Path(PACKET)) == PIN == record["packetPin"] == info["packetPin"]
    assert info["registration"] == record["registration"] == REG
    assert info["queuePin"] == record["queuePin"]
    assert sha(inv) == info["codePin"] == record["codePin"]
    assert read(inv)[OP] == record["operatorPin"] == sha(Path(OP))
    data = record["aggregate"]
    assert data["view"] == 1 and not data["outerRead"] and data["pairs"] == 1125
    rows = [r for r in data["rows"] if r[1:3] == [4, "PCA"]]
    assert [r[0] for r in rows] == ["events", "isear"]
    messages = {}
    for target, use in (("G", "A/B/J"), ("S", "PARAGON")):
        stream = []
        for row in rows:
            src, _, _, n, local, _, centered, _, delta, *_ = row
            assert n == 5 and abs(centered - local - delta) < 1e-7 and delta < 0
            stream.append(
                {
                    "schema": "NS1.2",
                    "from": "T",
                    "to": target,
                    "id": "TP225-pca4-recentered-" + src,
                    "revision": 1,
                    "supersedes": None,
                    "consumer": use,
                    "scope": "exposed",
                    "status": record["sheet"]["verdict"],
                    "population": ("Crowd-enVENT" if src == "events" else "ISEAR")
                    + " development stories",
                    "target": "reconstruction in the target archive",
                    "cutoff": "inner development partition",
                    "horizon": "same observed story",
                    "availability": "masked content mean and target training center",
                    "outcome": "development variation explained",
                    "metric": "mean paired R2 difference",
                    "unit": "fraction of variation",
                    "direction": "higher",
                    "gain_sign": "imported minus local",
                    "estimate": delta,
                    "interval": None,
                    "n": None,
                    "reason": "Five overlapping fits. No independent-unit count or sampling interval for the mean.",
                    "rival": "native width-four PCA",
                    "limit": "No outer groups or behavioral outcomes scored.",
                    "action": "compare transfer limits only",
                    "report": "INDEX.md",
                    "cost": {
                        "charged": True,
                        "seconds": record["seconds"],
                        "scope": "full TP225-transport once across rows and recipients",
                    },
                }
            )
        messages[f"to-{target}.jsonl"] = stream
    header = {
        "schema": "NS1.2",
        "sender": "T",
        "registration": REG,
        "sourcePins": {
            p.as_posix(): sha(p) for p in (Path(PACKET), plan, inv, RESULT, REPORT)
        },
        "operatorPins": {
            k: sha(Path(k))
            for k in (
                OP,
                "scripts/w39_dec19c_ns1.py",
                "scripts/w39_dec19c_transfer_leaf.py",
            )
        },
        "seed": "deterministic PCA, no random initialization",
        "splitVersion": "TP225 masked layer four, five grouped development splits",
        "releaseClass": "Class P aggregate only",
    }
    return header, messages


def write(dst):
    header, msgs = expected()
    dst.mkdir(parents=True, exist_ok=False)
    (dst / "INDEX.md").write_bytes(INDEX.encode())
    for name, group in msgs.items():
        (dst / name).write_bytes(
            b"".join(
                (
                    json.dumps(row, allow_nan=False, separators=(",", ":")) + "\n"
                ).encode()
                for row in group
            )
        )
    header.update(
        utc=datetime.now(UTC).isoformat(),
        files={p.name: meta(p) for p in sorted(dst.iterdir())},
    )
    (dst / "manifest.json").write_bytes((json.dumps(header, indent=2) + "\n").encode())


def verify(dst):
    head, msgs = expected()
    record = json.loads((dst / "manifest.json").read_bytes())
    assert datetime.fromisoformat(record.pop("utc")).utcoffset().total_seconds() == 0
    files = record.pop("files")
    assert record == head and set(files) == {"INDEX.md", *msgs}
    assert {p.name for p in dst.iterdir()} == {*files, "manifest.json"}
    assert (dst / "INDEX.md").read_bytes() == INDEX.encode()
    seen = {}
    for name, info in files.items():
        p = dst / name
        assert (
            not p.is_symlink()
            and p.resolve().parent == dst.resolve()
            and info == meta(p)
        )
        if name in msgs:
            rows = [json.loads(line) for line in p.read_bytes().splitlines()]
            assert rows == msgs[name]
            for row in rows:
                assert accept(row, name[3], seen) and not accept(row, name[3], seen)
    return len(seen)


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        test = Path(tmp) / "snapshot"
        write(test)
        assert verify(test) == 4
        path = test / "to-S.jsonl"
        path.write_bytes(path.read_bytes() + b" ")
        try:
            verify(test)
        except AssertionError:
            pass
        else:
            raise AssertionError("Stale file hash accepted")
    if not LEAF.exists():
        write(LEAF)
    print(verify(LEAF), sha(LEAF / "manifest.json"))
