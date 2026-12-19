"""Release two aggregate, already checked contrasts from block 189. No raw data reader."""

import json
import math
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from w39_dec19c import PACKET, PIN, PUBLIC, REG
from w39_dec19c_ns1 import accept, meta, sha

LEAF = Path("docs/exchange/NS1/T/dec19c/02-check")
BASE = Path(PUBLIC) / "block-189"
KEYS = {"G": "TP228-overlap", "S": "TP233-balanced"}
INDEX = """# ToMpathy · December 19 · two checks on previously examined panels

[Ghost](to-G.jsonl) · [Sounding Line](to-S.jsonl) · [Hashes](manifest.json) · [Unit ledger](../../../../r42/DEC19C_UNIT_STATE.md)

**Ghost · shared words.** In the [Arena test](../../../../r48/R42-TP228-overlap.md), the first draw supplied fitting and validation. The second supplied 13,784 decisive ballots across 13,010 normalized prompt groups. Both draws had been examined before. A prompt can occur in both. Mean loss fell from .601352 to .601257 nats, well short of .005. The 95% interval resamples 2,000 sets of whole prompt groups on fixed predictions, weighting by decisions. A separate group split changed the sign. No assumption that a voter is the prompt author.

**Sounding Line · an opening within seven days.** The [posting test](../../../../r48/R42-TP233-balanced.md) used an earlier 852-writer panel, training on 35,071 eligible origins, validating on 11,652 and testing on 9,763 later openings from 604 writers. There were 8,790 recorded returns. The same writer can appear in successive periods. Equal writer weight saved .005011 nats with a 95% interval from 2,000 whole-writer draws on fixed forecasts. With equal opening weight, mean loss increased from .324134 to .325423. The first estimate is a mean of within-writer differences. The displayed opening losses answer a different question. The one-day gain was negative. This concerns observation in an archive only.

Neither contrast was randomized. Both arms had zero false passes in 200 focal controls. These are separate sources and estimands. Counts are never pooled. No personal records, private model, policy deployment, recipient receipt or independent replication. Source release and consumer verification are separate.
"""


def read(p):
    return json.loads(p.read_bytes())


def payloads():
    assert sha(Path(PACKET)) == PIN
    plan = read(BASE / "spark_cpu-plan.json")
    inv = BASE / "spark-code.json"
    assert plan["packetPin"] == PIN and plan["registration"] == REG
    assert sha(inv) == plan["codePin"]
    pins = {
        PACKET: PIN,
        inv.as_posix(): sha(inv),
        (BASE / "spark_cpu-plan.json").as_posix(): sha(BASE / "spark_cpu-plan.json"),
    }
    output = {}
    for to, job in KEYS.items():
        path = BASE / "results" / (job + ".json")
        report = Path("docs/exchange/r48") / f"R42-{job}.md"
        pins.update({p.as_posix(): sha(p) for p in (path, report)})
        doc = read(path)
        assert doc["unit"] == job and doc["registration"] == REG
        assert doc["queuePin"] == plan["queuePin"] and doc["codePin"] == plan["codePin"]
        assert doc["operatorPin"] == read(inv)[doc["sheet"]["files"][1]]
        assert doc["aggregate"]["rows"] == doc["sheet"]["rows"]
        assert "Class P." in report.read_text(encoding="utf8")
        a = doc["aggregate"]["rows"][0]
        if to == "G":
            assert a[:5] == ["draw", "all", "pooled", 13784, 13010]
            assert math.isclose(a[5] - a[6], a[7], abs_tol=1e-12) and a[10] == 0
            n, gain, ci = a[4], a[7], a[8:10]
            assert ci[0] < 0 < ci[1] < 0.005
            description = {
                "consumer": "C/D/E/H/I",
                "population": "Arena second draw, normalized prompt groups",
                "cutoff": "before the decisive vote",
                "outcome": "human vote for one answer",
                "rival": "pooled answer features",
                "limit": "Previously examined panels. Shared prompts across draws. The interval includes zero.",
                "target": "decisive preference",
                "horizon": "one recorded vote",
                "availability": "prompt and both completed answers",
            }
        else:
            assert a[:4] == [7, "log loss", 9763, 604] and a[9] == 0 and a[4] < a[5]
            n, gain, ci = a[3], a[6], a[7:9]
            detail = doc["aggregate"]["diagnostics"]["7"]
            assert [detail[k] for k in ("train", "dev", "seen")] == [35071, 11652, 8790]
            assert 0 < ci[0] < 0.005 < gain < ci[1]
            description = {
                "consumer": "DYAD/REPAIR",
                "population": "Blog Authorship later months, writers",
                "cutoff": "current untied opening",
                "outcome": "another opening recorded within seven days",
                "rival": "calendar and posting history, equal training weight per writer",
                "limit": "Exploratory. Equal opening weights reverse the direction. The archive can miss posts.",
                "target": "appearance in the same observed period",
                "horizon": "seven days",
                "availability": "prior untied history, current reading and calendar position",
            }
        output[f"to-{to}.jsonl"] = {
            "schema": "NS1.2",
            "from": "T",
            "to": to,
            "id": job + "-primary",
            "revision": 1,
            "supersedes": None,
            "scope": "exposed",
            "status": doc["sheet"]["verdict"],
            "estimate": gain,
            "interval": ci,
            "n": n,
            "metric": "paired log-loss gain",
            "unit": "nats per decision"
            if to == "G"
            else "mean nats per opening, weighted equally across writers",
            "direction": "higher",
            "reason": "aggregate comparison on previously inspected data",
            "action": "compare limits only",
            "report": "INDEX.md",
            "gain_sign": "rival loss minus candidate loss",
            "cost": {
                "charged": False,
                "reason": "prediction only, no action or intervention",
            },
            **description,
        }
    return output, pins


def manifest():
    _, pins = payloads()
    return {
        "schema": "NS1.2",
        "sender": "T",
        "registration": REG,
        "sourcePins": pins,
        "operatorPins": {
            **{
                name: read(BASE / "spark-code.json")[name]
                for name in (
                    "scripts/w39_dec19c_observation.py",
                    "scripts/w39_dec19c_ablation.py",
                )
            },
            **{
                p.as_posix(): sha(p)
                for p in map(
                    Path,
                    ("scripts/w39_dec19c_exchange.py", "scripts/w39_dec19c_ns1.py"),
                )
            },
        },
        "releaseClass": "Class P aggregates only",
        "seed": {"G": 19228, "S": 19267633},
        "splitVersion": {"G": "draw", "S": "frozen panel, later months, seven days"},
    }


def write(dst):
    dst.mkdir(parents=True, exist_ok=False)
    (dst / "INDEX.md").write_bytes(INDEX.encode())
    for name, row in payloads()[0].items():
        (dst / name).write_bytes(
            (json.dumps(row, allow_nan=False, separators=(",", ":")) + "\n").encode()
        )
    info = manifest()
    info.update(
        utc=datetime.now(UTC).isoformat(),
        files={p.name: meta(p) for p in sorted(dst.iterdir())},
    )
    (dst / "manifest.json").write_bytes(
        (json.dumps(info, indent=2, allow_nan=False) + "\n").encode()
    )


def verify(dst):
    expected = payloads()[0]
    m = read(dst / "manifest.json")
    assert set(m["files"]) == {"INDEX.md", *expected}
    assert {x.name for x in dst.iterdir()} == {*m["files"], "manifest.json"}
    assert datetime.fromisoformat(m["utc"]).utcoffset().total_seconds() == 0
    assert {k: v for k, v in m.items() if k not in ("utc", "files")} == manifest()
    assert (dst / "INDEX.md").read_bytes() == INDEX.encode()
    seen = {}
    for file, entry in m["files"].items():
        p = dst / file
        assert (
            p.resolve().parent == dst.resolve()
            and not p.is_symlink()
            and entry == meta(p)
        )
        if file in expected:
            row = read(p)
            assert row == expected[file] and entry["rows"] == 1
            assert accept(row, file[3], seen) and not accept(row, file[3], seen)
    return seen


def main():
    with TemporaryDirectory() as folder:
        sample = Path(folder) / "test"
        write(sample)
        records = verify(sample)
        row = read(sample / "to-G.jsonl")
        (sample / "to-S.jsonl").write_bytes(b"{}\n")
        for fail in (
            lambda: verify(sample),
            lambda: accept(row, "S", records),
            lambda: accept(dict(row, report="../INDEX.md"), "G", records),
            lambda: accept(dict(row, estimate=float("nan")), "G", records),
            lambda: accept(dict(row, n=1), "G", records),
        ):
            try:
                fail()
            except (AssertionError, ValueError):
                continue
            raise AssertionError("bad exchange accepted")
    if not LEAF.exists():
        write(LEAF)
    print(len(verify(LEAF)), sha(LEAF / "manifest.json"))


if __name__ == "__main__":
    main()
