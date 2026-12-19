"""NS1.1 released aggregates only. No input records and no messaging."""

import hashlib
import json
import math
from datetime import UTC, datetime
from pathlib import Path

from w39_dec18b import PIN, PUBLIC, REG

ROOT = Path("docs/exchange/NS1/T")


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def dumps(o):
    return json.dumps(o, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def get(k):
    (file,) = Path(PUBLIC).glob(f"block-*/results/{k}.json")
    return json.loads(file.read_bytes())


def rows():
    results = {
        p.stem: get(p.stem)["aggregate"]
        for p in Path(PUBLIC).glob("block-*/results/*.json")
    }
    x = results["TP217-source"]
    yield (
        "GS",
        "TP217-source",
        "SOURCE",
        "fixture",
        "gain from regime disclosure",
        x["informed"] - x["fixed"],
        "payoff",
        "higher",
        None,
        "best fixed source",
        None,
    )
    for n in (0, 16):
        q = next(t for t in results["TP217-regimes"]["rows"] if t[0] == n)
        yield (
            "G",
            "TP217-regimes",
            "SOURCE",
            "synthetic",
            f"payoff after switch with {n} earlier pairs",
            q[3],
            "payoff",
            "higher",
            None,
            "archive .7806",
            None,
        )
    for name, risk, gain in results["TP218-anchor"]["rows"]:
        if name in [
            "silent",
            "information/information",
            "avoidable/avoidable",
            "current/avoidable",
        ]:
            yield (
                "GS",
                "TP218-anchor",
                "LOOK",
                "synthetic",
                name,
                risk,
                "expected squared loss",
                "lower",
                100000,
                "silent",
                None,
            )
    for name, risk, gain in results["TP218-shift"]["rows"][1:]:
        yield (
            "GS",
            "TP218-shift",
            "LOOK",
            "synthetic",
            name,
            gain,
            "risk saved",
            "higher",
            100000,
            "original silent law",
            None,
        )
    for t in results["TP218-grid"]["rows"]:
        if t[1] == 0.65 and t[2] == "stable":
            yield (
                "GS",
                "TP218-grid",
                "LOOK",
                "synthetic",
                t[0] + " .65 with refusals and .05 cost",
                t[7],
                "net saving",
                "higher",
                80000,
                "silent",
                None,
            )
    for t in results["TP216-made"]["rows"]:
        if t[0] in ("continuous", "4", "scalar") and t[1] == "inspect":
            yield (
                "G",
                "TP216-made",
                "D",
                "synthetic",
                t[0] + " four-component gain",
                t[5] - t[6],
                "nats saved",
                "higher",
                t[2],
                "direct",
                None,
            )
    for t in results["TP219-practice"]["rows"]:
        if t[0] in ("changed", "ambiguous") and t[1] == "voluntary correction":
            yield (
                "GS",
                "TP219-practice",
                "RELEASE",
                "synthetic",
                t[0] + " all-visible gain",
                t[-2] - t[-1],
                "nats saved",
                "higher",
                t[2],
                "instrumental planning",
                None,
            )
    t = results["TP215-bind"]
    yield (
        "S",
        "TP215-bind",
        "CW",
        "exposed",
        "eligible five-way displays",
        t["eligible"],
        "count",
        "coverage",
        t["bound"],
        "all bound displays",
        None,
    )
    for key in ["TP215-six", "TP215-depth"]:
        t = results[key]
        pair = t["paired"] if key == "TP215-six" else t["comparisons"]["ordinary"]
        yield (
            "S",
            key,
            "CW",
            "exposed",
            "earlier choices against two-part rival",
            pair["gain"],
            "nats per writer saved",
            "higher",
            pair["people"],
            "ordinary two-part",
            pair["interval"],
        )
    for t in results["TP215-retain"]["rows"][:4]:
        yield (
            "S",
            "TP215-retain",
            "CW",
            "exposed",
            "original span at " + t[1],
            t[7],
            "mean proportion remaining",
            "descriptive",
            t[3],
            "full insertion at origin",
            None,
        )
    yield (
        "S",
        "TP220-editor",
        "RELEASE",
        "fixture",
        "delivered violations",
        sum(t[-1] for t in results["TP220-editor"]["rows"]),
        "count",
        "lower",
        96,
        "96 attempted violations",
        None,
    )
    yield (
        "S",
        "TP221-tasks",
        "GAME",
        "fixture",
        "passing checks",
        sum(t[3] for t in results["TP221-tasks"]["rows"]),
        "count",
        "higher",
        300,
        "independent evaluation",
        None,
    )
    for s in ["immediate", "delayed", "tie"]:
        a = [
            t
            for k in ("TP222-factorial", "TP222-expand")
            for t in results[k]["rows"]
            if t[1] == s
        ]
        yield (
            "GS",
            "TP222-expand",
            "I",
            "synthetic",
            s + " selected train gap",
            sum(t[10] for t in a) / len(a),
            "mean objective gap",
            "lower",
            len(a),
            "exact same-cell Gibbs",
            None,
        )
    t = next(
        r for r in results["TP222-power"]["rows"] if r[:4] == [0.5, 0.05, 0.1, 0.2]
    )
    yield (
        "S",
        "TP222-power",
        "RELEASE",
        "synthetic",
        "5 point design, .5 base, .1 loss, .2 ICC",
        t[7],
        "planned people",
        "descriptive",
        None,
        "four arms",
        "planning only",
    )
    # Append new identifiers. Previously issued records stay byte-identical.
    if "G68" not in results:
        return
    for k, question in [
        ("G69", "full menu against compact direct"),
        ("G70", "any loss of inserted span at 20 changes"),
        ("G71", "uptake with earlier completed-session history"),
        ("G72", "uptake on doubly held tasks and writers"),
        ("TP215-augment", "ordinary menu augmented at development scale"),
        ("TP215-joint", "augmented menu with prompt exclusion"),
        ("TP220-replay", "frozen menu against ordinary two-part"),
    ]:
        z = results[k]
        a = z["paired"]["full"] if k == "TP220-replay" else z["paired"]
        yield (
            "S",
            k,
            "CW",
            "exposed",
            question,
            a["gain"],
            "nats per decision, writer average",
            "higher",
            a["people"],
            z.get("rival", "direct" if k == "G69" else "ordinary two-part"),
            a["interval"],
        )
    z = results["TP215-joint"]["paired"]
    yield (
        "GS",
        "TP215-joint",
        "CW",
        "exposed",
        "joint loss with equal task weighting",
        z["taskGain"],
        "nats per decision, task average",
        "higher",
        z["tasks"],
        "ordinary two-part",
        z["taskInterval"],
    )
    for target, item in results["TP216-visible"]["paired"].items():
        a = item["sparseVsRival"]
        yield (
            "GS",
            "TP216-visible",
            "D",
            "exposed",
            target + " sparse gain",
            a["gain"],
            "nats per decision, writer average",
            "higher",
            a["people"],
            item["rival"],
            a["interval"],
        )
    for target, item in results["TP219-removal"]["paired"].items():
        a = item["person"]
        yield (
            "GS",
            "TP219-removal",
            "RELEASE",
            "synthetic",
            target + " under removal",
            a[0],
            "nats per generated person",
            "higher",
            194,
            "planning",
            a[1:],
        )
    for k in ("TP216-replication", "TP216-interaction"):
        for t in results[k]["rows"]:
            if k == "TP216-interaction" and t[1] != "all":
                continue
            n, v, lo, hi, _ = t[-5:]
            yield (
                "G",
                k,
                "D",
                "synthetic",
                t[0] + " independent worlds",
                v,
                "nats saved",
                "higher",
                n,
                "random" if k == "TP216-replication" else t[0],
                [lo, hi],
            )
    a = results["TP216-transfer"]["contrast"]["person"]
    yield (
        "G",
        "TP216-transfer",
        "D",
        "synthetic",
        "supplied source mapping",
        a[0],
        "nats saved",
        "higher",
        300,
        "additive",
        a[1:],
    )
    for t in results["TP216-cost"]["rows"]:
        if t[0] in ("null", "scalar") and t[1] == "direct" and t[2] in (0, 0.02):
            yield (
                "G",
                "TP216-cost",
                "D",
                "synthetic",
                f"{t[0]} width at {t[2]:g}",
                t[5],
                "coordinates",
                "descriptive",
                t[3],
                "direct development selection",
                None,
            )
    yield (
        "S",
        "TP220-layout",
        "RELEASE",
        "fixture",
        "unsafe outputs after stable routing",
        sum(t[-2] for t in results["TP220-layout"]["rows"]),
        "violations",
        "lower",
        17280,
        "unfiltered routing",
        None,
    )
    for a in results["TP217-hidden"]["rows"]:
        if a[0] == 0 and a[1] == 16 and a[3] == "payoff":
            yield (
                "GS",
                "TP217-hidden",
                "SOURCE",
                "synthetic",
                f"wrong first source after 16 pairs, no refusal, {a[2]}",
                a[6],
                "probability",
                "lower",
                None,
                "fully informed first decision",
                None,
            )
    for a in results["TP217-hazard"]["rows"]:
        if a[0] == 16 and a[1] in (0, 0.25) and a[2] == 0:
            yield (
                "GS",
                "TP217-hazard",
                "SOURCE",
                "synthetic",
                f"archive crosses stable history after 16 pairs, refusal {a[1]:g}",
                a[10],
                "flip probability",
                "descriptive",
                None,
                "fixed archive",
                None,
            )
    for key, value in results["TP219-correction"]["comparisons"].items():
        x = value["person"]
        yield (
            "GS",
            "TP219-correction",
            "RELEASE",
            "synthetic",
            f"{key} after removal, practice trend",
            x[0],
            "nats saved per decision",
            "higher",
            480,
            "planning",
            x[1:],
        )
    for a in results["TP219-portability"]["rows"]:
        if a[0] == 0.75 and a[1] == 0:
            yield (
                "GS",
                "TP219-portability",
                "RELEASE",
                "synthetic",
                "reversal crossing, .75 trend reliability",
                a[7],
                "flip probability",
                "descriptive",
                None,
                "history-blind correction",
                None,
            )
    for a in results["TP221-reversal"]["rows"]:
        if a[0] == "learn" and a[1] == 0.4:
            yield (
                "S",
                "TP221-reversal",
                "GAME",
                "synthetic",
                f"learning start, .40 changes, {a[2]} goal",
                a[7],
                "target lower bound",
                "higher",
                None,
                "common difficulty and missing-outcome rule",
                None,
            )
    for a in results["TP222-stop"]["rows"]:
        if a[0] == 1 and a[1] == 0.1:
            yield (
                "GS",
                "TP222-stop",
                "RELEASE",
                "synthetic",
                f"completion under stop credit one, tau .1, {a[2]}",
                a[5],
                "completion probability",
                "higher",
                12,
                "same reference and available plans",
                None,
            )


def validate(last, row):
    key = (row["from"], row["to"], row["id"])
    if key in last:
        old = last[key]
        if row["revision"] == old["revision"] and row == old:
            return False
        if (
            row["revision"] != old["revision"] + 1
            or row["supersedes"] != old["revision"]
        ):
            raise ValueError("Stale or changed revision")
    elif row["revision"] != 1 or row["supersedes"] is not None:
        raise ValueError("Missing initial release")
    if row["estimate"] is None or not math.isfinite(row["estimate"]):
        raise ValueError("Missing numeric release")
    assert (ROOT / row["report"]).resolve().is_relative_to(
        Path("docs/exchange/r48").resolve()
    ) and (ROOT / row["report"]).is_file()
    last[key] = row
    return True


def release():
    ROOT.mkdir(exist_ok=True, parents=True)
    paths = {}
    sources = {}
    ops = {}
    sent = {}
    for recipient in ["G", "S"]:
        lines = []
        for (
            rec,
            k,
            c,
            scope,
            target,
            v,
            metric,
            direction,
            n,
            rival,
            interval,
        ) in rows():
            if recipient not in rec:
                continue
            q = get(k)
            sheet = q["sheet"]
            sources[k] = q["sourceReceiptPin"]
            ops[k] = q["operatorPin"]
            line = {
                "schema": "NS1.1",
                "from": "T",
                "to": recipient,
                "id": k + "-" + hashlib.sha256(target.encode()).hexdigest()[:10],
                "revision": 1,
                "supersedes": None,
                "consumer": c,
                "scope": scope,
                "status": sheet["verdict"],
                "population": sheet["size"].split(" Elapsed")[0],
                "cutoff": {
                    "TP215-bind": "verified display",
                    "TP215-retain": "after verified insertion",
                    "TP215-six": "before selection",
                    "TP215-depth": "strictly earlier completed sessions",
                    "TP217-source": "after the first reading",
                    "G69": "before selection",
                    "G70": "after verified insertion",
                    "G71": "earlier completed sessions only",
                    "G72": "before uptake on excluded prompt bucket",
                    "TP215-augment": "before selection",
                    "TP215-joint": "before selection on excluded prompt bucket",
                    "TP220-replay": "before selection",
                    "TP216-visible": "at menu display",
                }.get(k, "fixed generated scenario before outcome"),
                "outcome": target,
                "metric": metric,
                "unit": metric,
                "direction": direction,
                "estimate": v,
                "interval": interval if isinstance(interval, list) else None,
                "n": n,
                "reason": "fixed writer-vector bootstrap"
                if isinstance(interval, list)
                else "descriptive, computed or enumerated value, no sampling interval or invented participant count",
                "rival": rival,
                "limit": sheet["limit"],
                "action": "check only",
                "report": f"../../r48/R42-{k}.md",
            }
            if k == "TP215-joint" and "task average" in metric:
                line["reason"] = "fixed task-vector bootstrap"
            if k in (
                "TP216-replication",
                "TP216-interaction",
                "TP219-removal",
                "TP219-correction",
                "TP216-transfer",
            ):
                line["reason"] = (
                    "whole generated worlds"
                    if k in ("TP216-replication", "TP216-interaction")
                    else "generated person bootstrap"
                )
            assert validate(sent, line)
            lines.append(dumps(line))
        p = ROOT / f"to-{recipient}.jsonl"
        payload = ("\n".join(lines) + "\n").encode()
        if p.exists():
            old = p.read_bytes()
            if not payload.startswith(old):
                raise ValueError("Existing NS1 rows changed")
            if old != payload:
                with p.open("ab") as f:
                    f.write(payload[len(old) :])
        else:
            p.write_bytes(payload)
        paths[p.name] = {"bytes": len(payload), "sha256": digest(p), "rows": len(lines)}
    same = next(iter(sent.values()))
    assert not validate(sent, same.copy())
    for changed in [
        dict(same, estimate=-999),
        dict(same, revision=0),
        dict(same, revision=2, supersedes=1, estimate=None),
    ]:
        try:
            validate(sent, changed)
        except ValueError:
            continue
        raise AssertionError("Bad revision accepted")
    path = ROOT / "manifest.json"
    date = (
        json.loads(path.read_bytes())["utc"]
        if path.exists()
        else datetime.now(UTC).isoformat()
    )
    doc = {
        "schema": "NS1.1",
        "sender": "T",
        "utc": date,
        "registration": REG,
        "packetPin": PIN,
        "sourcePins": sources,
        "operatorPins": ops,
        "releaseClass": "P aggregates and generated fixtures",
        "seedSplit": "seed 0 per unit, TP218 registered anchor 91391 + i, exposed person 60/20/20",
        "files": paths,
    }
    previous = json.loads(path.read_bytes()) if path.exists() else None
    if previous != doc:
        if previous:
            assert previous["registration"] == REG and previous["packetPin"] == PIN
            for field in ["sourcePins", "operatorPins"]:
                assert all(doc[field][k] == v for k, v in previous[field].items())
            doc["utc"] = datetime.now(UTC).isoformat()
        path.write_bytes((json.dumps(doc, indent=2) + "\n").encode())
    print(paths)


if __name__ == "__main__":
    release()
