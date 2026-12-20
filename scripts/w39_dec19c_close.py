"""Verify and preserve the Sunday close from two public aggregate tables."""

import json
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from w39_dec19c import PACKET, PIN, PUBLIC, REG
from w39_dec19c_ns1 import accept, meta, sha

LEAF = Path("docs/exchange/NS1/T/dec19c/04-close")
INDEX = """# December 20 · What did the extra information buy?

[Ghost](to-G.jsonl) · [Sounding Line](to-S.jsonl) · [Manifest](manifest.json)

**Ghost.** [Single to multiple turns](../../../../r48/R42-TP228-one-to-many.md) asks whether a forecast learned on single-turn votes carries over. On 1,841 decisive ballots from 1,822 prompt groups, adding prompt interactions raised loss from .62698 to .62941 nats. The estimated saving was −.00243 (−.00537 to .00065), below the .005 margin. The 95% interval uses 2,000 draws of whole prompt groups with ballots weighted equally. Zero of 200 sign controls passed. The observed split is by turn count. A prompt can recur across the two draws.

**Sounding Line.** [Counting each earlier session once](../../../../r48/R42-TP229-session.md) gave a writer-weighted saving of −.00166 nats per display (−.01037 to .00851) on 6,646 eligible displays from 42 previously examined writers. Giving each of the 20 prompts equal weight gave −.00625 (−.01082 to −.00147). Across displays the losses were .50406 and .50986 for display and session counting. Both 95% intervals use 2,000 draws of the indicated group. Both estimates concern the same displays. They address acceptance, not which option would help a writer.

These are exploratory contrasts on fixed forecasts from previously used panels. Neither assignment was randomized. The workstation operator is pinned at commit `1c0d321`, before the Spark calendar repair. The rows report worker seconds for each new comparison only. Each cost is charged once. The earlier snapshots stand. No receipt, use by a recipient or independent replication is assumed.
"""


def expected():
    assert sha(Path(PACKET)) == PIN
    sources = {PACKET: PIN}
    ops = {
        n: sha(Path(n))
        for n in ("scripts/w39_dec19c_ns1.py", "scripts/w39_dec19c_close.py")
    }
    messages = {}
    for target, n, host, name, op in [
        ("G", 204, "spark", "TP228-one-to-many", "ties"),
        ("S", 214, "workstation", "TP229-session", "support"),
    ]:
        folder = Path(PUBLIC) / f"block-{n}"
        plan = folder / f"{host}_cpu-plan.json"
        code = folder / f"{host}-code.json"
        result = folder / "results" / (name + ".json")
        page = Path(f"docs/exchange/r48/R42-{name}.md")
        data = json.loads(result.read_bytes())
        job = json.loads(plan.read_bytes())
        assert job["registration"] == data["registration"] == REG
        assert data["unit"] == name and job["packetPin"] == data["packetPin"] == PIN
        assert job["queuePin"] == data["queuePin"]
        assert job["codePin"] == data["codePin"] == sha(code)
        script = f"scripts/w39_dec19c_{op}.py"
        # The support operator's calendar check changed after W's release.
        # Bind the original source in the frozen code inventory on both hosts.
        ops[script] = json.loads(code.read_bytes())[script]
        assert ops[script] == data["operatorPin"]
        assert data["sheet"]["verdict"] == "Description"
        for f in (plan, code, result, page):
            sources[f.as_posix()] = sha(f)
        rows = data["aggregate"]["rows"]
        if target == "G":
            (r,) = [r for r in rows if r[:2] == ["draw", "all"]]
            assert (
                r[2:4] == [1841, 1822] and abs(r[4] - r[5] - r[6]) < 1e-10 and r[9] == 0
            )
            details = {
                "consumer": "A/B/J",
                "population": "Arena draw two, prompt groups with decisive multi-turn votes",
                "target": "transfer from single-turn training to multi-turn decisions",
                "cutoff": "before the recorded vote",
                "horizon": "same ballot",
                "availability": "displayed prompt and two answers",
                "outcome": "recorded choice",
                "rival": "same pooled features without prompt interactions",
                "gain_sign": "rival loss minus expanded loss",
                "limit": "Prompt groups can recur. No conclusion about welfare.",
                "n": r[3],
                "estimate": r[6],
                "interval": r[7:9],
                "unit": "nats per ballot",
            }
        else:
            (r,) = [r for r in rows if r[:3] == ["all", "displays", "sessions"]]
            assert r[3:6] == [6646, 42, 20]
            details = {
                "consumer": "DYAD/REPAIR",
                "population": "CoAuthor writers with eligible prior displays",
                "target": "writer-weighted change in acceptance loss",
                "cutoff": "before the menu decision",
                "horizon": "same display",
                "availability": "completed earlier displays from other task folds",
                "outcome": "dismissal or acceptance",
                "rival": "each past display counts once",
                "gain_sign": "display loss minus equal-session loss",
                "limit": "Exposed writers. Does not establish option quality or value.",
                "n": r[4],
                "estimate": r[8],
                "interval": r[9:11],
                "unit": "nats per display weighted equally by writer",
            }
        messages[f"to-{target}.jsonl"] = [
            {
                "schema": "NS1.2",
                "from": "T",
                "to": target,
                "id": name + "-primary",
                "revision": 1,
                "supersedes": None,
                "scope": "exposed",
                "status": data["sheet"]["verdict"],
                "metric": "paired log-loss contrast",
                "direction": "higher",
                "reason": "previously examined panels",
                "action": "compare limits only",
                "report": "INDEX.md",
                "cost": {
                    "charged": True,
                    "seconds": data["seconds"],
                    "scope": "new diagnostic only",
                },
                **details,
            }
        ]
    return {
        "schema": "NS1.2",
        "sender": "T",
        "registration": REG,
        "sourcePins": sources,
        "operatorPins": ops,
        "seed": "prompt groups 19228, sign controls 19228700 + j, writer draws keyed by TP229-propensity/all/displays/sessions",
        "splitVersion": "draw two and held-task menu forecasts",
        "releaseClass": "Class P aggregate only",
    }, messages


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
        assert verify(test) == 2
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
