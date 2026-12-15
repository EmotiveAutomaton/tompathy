"""Link the completed Q74 reading to the original direct-reply outcome on Spark."""

import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np
import word_table_lane as lane
from day_need import CHANGE, NEEDS, validate
from rapid_gpu import require_pin
from w39_leg40_awards import source_table
from w39_leg40_gpu import hash_ids
from w39_leg40_vectors import save_batch


def mark_at_position(row, i, alternate):
    if alternate is None:
        return row["values"]["B-need"]
    needs, directions = alternate
    if needs[i] < 0:
        return None
    return {"need": tuple(NEEDS)[needs[i]], "change": tuple(CHANGE)[directions[i]]}


def bind(week, check, workstation_marks=False):
    job = week / "jobs/Q74"
    intake = week / "cards/TP137-intake"
    done = lane.read(job / "done.json")
    proof = lane.read(intake / "result.json")
    require_pin(intake / "rows.npz", proof["privateTablePin"])
    require_pin(job / "input-binding.json", done["sourceBinding"])
    binding = lane.read(job / "input-binding.json")
    pins = {
        "Q74": lane.pin(job / "done.json"),
        "intake": lane.pin(intake / "result.json"),
    }
    alternate = None
    expected_valid = done["arms"]["B-need"]["valid"]
    if workstation_marks:
        from w39_week41_paired_needs import decode, delivered

        blob, meta = delivered(week, "G45")
        if meta["input"]["orderPin"] != binding["orderPin"] or meta["rows"] != done["rows"]:
            raise ValueError("Workstation need codes differ from the Q74 roster")
        alternate = decode(blob, meta)
        expected_valid = meta["valid"]
        pins.update(G45=meta["sourceReceiptPin"], codes=meta["codesPin"])
    cache = week / ("week42/inputs/forum-need-outcomes-W" if workstation_marks else "week41/inputs/forum-need-outcomes")
    cache.mkdir(parents=True, exist_ok=True)
    data, manifest = cache / "joined.npz", cache / "binding.json"
    if manifest.exists():
        rec = lane.read(manifest)
        if rec["sources"] != pins:
            raise ValueError("The saved need/outcome join has different sources")
        require_pin(data, rec["sha256"])
        return data, rec

    _, direct, _, awards, _, unknown, _, comments = source_table(
        week, check, "TP127-prior"
    )
    by_key = {}
    for key, (root, parent, _, _) in comments.items():
        if root == parent:
            opaque = hashlib.sha256(("Q64:41:" + str(key)).encode()).hexdigest()
            by_key[opaque] = (key, root)
    rows_file = job / "rows.jsonl"
    require_pin(rows_file, done["rowsPin"])
    marks, order, marked_threads = {}, [], Counter()
    valid_threads = Counter()
    with rows_file.open(encoding="utf8") as f:
        for i, line in enumerate(f):
            if i % 2048 == 0:
                check()
            row = json.loads(line)
            key, thread = by_key[row["id"]]
            value = mark_at_position(row, i, alternate)
            if key in marks or (value is not None and validate(value) is None):
                raise ValueError("Duplicate or malformed Q74 answer")
            order.append(row["id"])
            marks[key] = value
            if value is not None:
                valid_threads[thread] += 1
                marked_threads[thread] += (
                    value["need"] == "competence" and value["change"] == "gain"
                )
    nvalid = sum(valid_threads.values())
    if (
        len(marks) != len(by_key)
        or len(marks) != done["rows"]
        or nvalid != expected_valid
        or hash_ids(order) != binding["orderPin"]
    ):
        raise ValueError("Q74 order or response coverage differs")
    roster = sorted(
        (ts, k, who, thread)
        for thread, items in direct.items()
        for ts, k, who, _, text in items
        if who not in unknown
        and isinstance(text, str)
        and text.strip().lower() not in ("", "[deleted]", "[removed]")
    )
    _, authors = np.unique([r[2] for r in roster], return_inverse=True)
    _, threads = np.unique([r[3] for r in roster], return_inverse=True)
    award = np.array([r[1] in awards for r in roster])
    with np.load(intake / "rows.npz", allow_pickle=False) as ref:
        if not all(
            np.array_equal(ref[k], v)
            for k, v in (("author", authors), ("thread", threads), ("award", award))
        ):
            raise ValueError("The original outcome, author or thread order differs")
    need_names, direction_names = list(NEEDS), list(CHANGE)
    need, direction, share = [], [], []
    for _, k, _, thread in roster:
        value = marks[k]
        need.append(need_names.index(value["need"]) if value else -1)
        direction.append(direction_names.index(value["change"]) if value else -1)
        share.append(
            marked_threads[thread] / valid_threads[thread]
            if valid_threads[thread]
            else np.nan
        )
    save_batch(
        data,
        need=np.asarray(need),
        change=np.asarray(direction),
        share=np.asarray(share),
        author=authors,
        thread=threads,
        award=award,
    )
    rec = {
        "sources": pins,
        "sha256": lane.pin(data),
        "eligible": len(roster),
        "direct": len(marks),
        "validDirect": nvalid,
        "eligibleAwards": int(award.sum()),
        "authors": len(set(authors)),
        "threads": len(set(threads)),
    }
    lane.write(manifest, rec)
    return data, rec


def measure(week, name, check):
    import op_awards as op

    workstation_marks = name.startswith("TP154-")
    file, rec = bind(week, check, workstation_marks)
    name = name.removeprefix("TP154-")
    with np.load(file, allow_pickle=False) as data:
        award, need, change, share, thread, author = (
            data[k] for k in ("award", "need", "change", "share", "thread", "author")
        )
    common = {"binding": rec, "missingEligible": int(sum(need < 0))}
    if name == "TP137-needs":
        counts = []
        for positive in (True, False):
            group = award == positive
            valid = group & (need >= 0)
            for i, label in enumerate(NEEDS):
                keep = valid & (need == i)
                counts.append(
                    {
                        "awarded": positive,
                        "need": "acceptance" if label == "belonging" else label,
                        "count": int(keep.sum()),
                        "validDenominator": int(valid.sum()),
                        "missing": int((group & ~valid).sum()),
                        "people": len(np.unique(author[keep])),
                        "byDirection": {
                            k: int((keep & (change == j)).sum())
                            for j, k in enumerate(CHANGE)
                        },
                    }
                )
        return dict(
            common,
            table=counts,
            limit="Shares use valid answers including none. The mark describes a reply. It supplies no evidence about why the opener awarded it.",
        )
    if name != "TP138-forum-marks":
        raise ValueError("Unregistered forum mark unit")
    test = lane.read(week / "week41/selftests/awards.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("Award operator selftest failed")
    keep = np.isfinite(share)
    check()
    tab = op.relative(award[keep], share[keep], thread[keep], m=0.0016, seed=41)
    return dict(
        common,
        table=tab,
        operatorPin=test["sha256"],
        rule=op.verdict(tab, "relative_beats_raw", m=0.0016),
        rowsUsed=int(keep.sum()),
        writersUsed=len(np.unique(author[keep])),
        limit="Each reply receives the proportion of valid answers from this reader in its thread marked competence gain. The predictor is constant within a thread. The centred value is mathematically zero.",
    )
