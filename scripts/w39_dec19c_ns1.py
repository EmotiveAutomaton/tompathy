"""Immutable NS1.2 binding snapshot. Fixture data only, checked independently of any recipient."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from w39_dec19c import PACKET, PIN, REG
from w39_dec19c_checks import manufactured

ROOT = Path("docs/exchange/NS1/T/dec19c/01-bind")
INDEX = """# ToMpathy · 01-bind · December 19

[Ghost](to-G.jsonl) · [Sounding Line](to-S.jsonl) · [Checksums](manifest.json)

Both streams carry only the packet's exact REVISION-1 check. Two equally likely later actions have the same history. Guessing without more evidence loses .5 per decision. One cue of reliability .65 reduces expected error to .35 and costs .05. The net gain is .10. The current request is fully observable. Only a subsequent instruction from its author changes the permitted act.

**For Ghost.** The frozen encoder gives content means and final tokens at layers 2, 4 and 5. Story fits see neither appraisal targets nor choice labels. Masking and length controls are separate. In the generated refusal grammar an outsider can request a reversal, but only the writer can authorize one. A withdrawn commitment stops binding immediately. Generalization and intervention results remain open.

**For Sounding Line.** The event starts when a five-option menu is displayed. Predict dismissal or the selected slot before insertion. At operation 50 count at least 80% literal survival separately from fractional survival. Unknown follow-up remains censored. Multiple insertions or ambiguous matches do not earn a label. Exclude alternative futures, task leakage and later evidence from current forecasts. Dialogue time begins before the partner reply. No qualified PRISM, Cheng or SycoDrift marker at first binding.

No human estimates in either stream. This milestone records a local check. Recipient receipt, comparison and replication have separate clocks.
"""


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rows():
    p = Path(PACKET)
    assert sha(p) == PIN
    row = next(
        json.loads(line)
        for line in p.read_text(encoding="utf8").splitlines()
        if line.startswith('{"schema":"NS1.2"')
    )
    assert abs(0.5 - (1 - 0.65) - row["cost"]["cue"] - row["estimate"]) < 1e-12
    manufactured()
    return {f"to-{r}.jsonl": dict(row, to=r) for r in "GS"}


def meta(p):
    return {
        "bytes": p.stat().st_size,
        "sha256": sha(p),
        "rows": len(p.read_bytes().splitlines()),
    }


def header():
    return {
        "schema": "NS1.2",
        "sender": "T",
        "registration": REG,
        "sourcePins": {PACKET: PIN},
        "operatorPins": {
            n: sha(Path(n))
            for n in ("scripts/w39_dec19c_ns1.py", "scripts/w39_dec19c_checks.py")
        },
        "releaseClass": "public exact fixture",
        "seed": "exact enumeration",
        "splitVersion": "REVISION-1",
    }


def accept(z, r, seen):
    assert (
        z["to"] == r
        and z["from"] == "T"
        and z["schema"] == "NS1.2"
        and z["report"] == "INDEX.md"
    )
    key = tuple(z[c] for c in ("from", "to", "id", "revision"))
    data = json.dumps(z, allow_nan=False, sort_keys=True)
    if key in seen:
        if seen[key] != data:
            raise ValueError("Conflicting fixture")
        return False
    seen[key] = data
    return True


def verify(root):
    h = json.loads((root / "manifest.json").read_bytes())
    expected = rows()
    assert set(h["files"]) == set(expected) | {"INDEX.md"}
    assert all(h[k] == v for k, v in header().items())
    assert datetime.fromisoformat(h["utc"]).utcoffset().total_seconds() == 0
    seen = {}
    for n, record in h["files"].items():
        p = root / n
        assert (
            p.resolve().parent == root.resolve()
            and not p.is_symlink()
            and meta(p) == record
        )
        if n in expected:
            z = json.loads(p.read_bytes())
            assert z == expected[n] and record["rows"] == 1
            assert accept(z, n[3], seen) and not accept(z, n[3], seen)
    return seen


def build(root):
    root.mkdir(parents=True, exist_ok=False)
    for name, z in rows().items():
        (root / name).write_bytes(
            (json.dumps(z, separators=(",", ":"), allow_nan=False) + "\n").encode()
        )
    (root / "INDEX.md").write_bytes(INDEX.encode())
    files = {p.name: meta(p) for p in sorted(root.iterdir())}
    (root / "manifest.json").write_bytes(
        (
            json.dumps(
                dict(**header(), utc=datetime.now(UTC).isoformat(), files=files),
                indent=2,
            )
            + "\n"
        ).encode()
    )


def test():
    with TemporaryDirectory() as tmp:
        p = Path(tmp) / "leaf"
        build(p)
        seen = verify(p)
        f = p / "to-G.jsonl"
        row = json.loads(f.read_bytes())
        f.write_bytes(f.read_bytes() + b" ")
        for fail in [
            lambda: verify(p),
            lambda: accept(row, "S", seen),
            lambda: accept(dict(row, report="../outside"), "G", seen),
            lambda: accept(dict(row, estimate=0.5), "G", seen),
            lambda: accept(dict(row, estimate=float("nan")), "G", seen),
        ]:
            try:
                fail()
            except (AssertionError, ValueError):
                continue
            raise AssertionError("Invalid snapshot accepted")


if __name__ == "__main__":
    test()
    if not ROOT.exists():
        build(ROOT)
    print("verified", len(verify(ROOT)), sha(ROOT / "manifest.json"))
