"""Paired comparisons whose numeric workstation inputs are held privately on Spark."""

import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin


def verify_reason_manifests(original, staged, source_pin):
    shared = {"fields", "pin", "rows"}
    if set(original) != shared | {"source"} or set(staged) not in (
        shared,
        shared | {"source"},
    ):
        raise ValueError("Unexpected negotiation manifest fields")
    if (
        original["source"] != source_pin
        or staged.get("source", source_pin) != source_pin
        or original["rows"] != 6180
        or original["fields"] != ["id", "text"]
        or any(original[k] != staged[k] for k in shared)
    ):
        raise ValueError("Outcomes and reason inputs have different sources")


def negotiation(week, name, check):
    import op_dyad as op
    from day_need import NEEDS, validate
    from w39_week41_dyads import opening_vectors
    from w39_week41_encode import read_inputs

    sent = week / "week41/inputs/paired-wave1/TP140.json"
    a = lane.read(sent)
    outcomes = np.asarray(a["rows"], dtype=int)
    if a["fields"] != [
        "like0",
        "like1",
        "points0",
        "points1",
        "priorityAgreement",
    ] or outcomes.shape != (1030, 5):
        raise ValueError("Unrecognised negotiation outcome table")
    test = lane.read(week / "week41/selftests/dyad.json")
    require_pin(Path(op.__file__), test["sha256"])
    if (
        not test["passed"]
        or not np.isin(outcomes[:, :2], range(1, 6)).all()
        or not np.isin(outcomes[:, 4], [0, 1, 3]).all()
    ):
        raise ValueError("Invalid operator or responses")
    manifest = week / "leg40/inputs/q62-turns.json"
    require_pin(manifest, a["turnManifestPin"])
    original = sent.parent / "Q65-source-manifest.json"
    require_pin(original, a["reasonManifestPin"])
    manifest_fields = lane.read(original)
    staged = lane.read(week / "week41/inputs/Q65.json")
    verify_reason_manifests(manifest_fields, staged, a["sourcePin"])
    require_pin(week / "week41/inputs/Q65.jsonl.gz", staged["pin"])
    _, play, _, turnpin = opening_vectors(week, check, folder=week / "jobs/Q62")
    rec = {
        "sourcePin": a["sourcePin"],
        "outcomePin": lane.pin(sent),
        "turnReceiptPin": turnpin,
        "operatorPin": test["sha256"],
    }
    if name == "TP140-likeness-reasons":
        job = week / "jobs/Q65"
        report = lane.read(job / "done.json")
        ids = [r["id"] for r in read_inputs(week, "Q65")]
        chunks = []
        offset = 0
        for file, pin in sorted(report["batches"].items()):
            check()
            p = job / report["batchDirectory"] / file
            require_pin(p, pin)
            with np.load(p, allow_pickle=False) as d:
                n = len(d["id"])
                if (
                    d["id"].tolist() != ids[offset : offset + n]
                    or d["x"].shape != (n, 384)
                    or not np.isfinite(d["x"]).all()
                ):
                    raise ValueError("Reason vectors lost alignment")
                chunks.append(d["x"].astype(float))
                offset += n
        if len(set(ids)) != offset or offset != report["valid"] or offset != 6180:
            raise ValueError("Missing reason observations")
        x = np.concatenate(chunks).reshape(1030, 2, 3, 384).mean(axis=2)
        rec.update(reasons=offset, sourceReceiptPin=lane.pin(job / "done.json"))
    else:
        job = week / "jobs/Q75"
        report = lane.read(job / "done.json")
        binding = job / "input-binding.json"
        require_pin(binding, report["sourceBinding"])
        arm = report["arms"]["B-need"]
        folder = job / "B-need"
        require_pin(folder / "rows.jsonl", arm["rowsPin"])
        require_pin(folder / "protocol.json", arm["protocolPin"])
        tags = [z for z in NEEDS if z != "none"]
        roster = lane.read(manifest)
        src = manifest.parent / roster["file"]
        require_pin(src, roster["sha256"])
        x = np.zeros((1030, 2, len(tags)))
        valid = 0
        marked = 0
        n = 0
        with (
            gzip.open(src, "rt", encoding="utf8") as f,
            (folder / "rows.jsonl").open(encoding="utf8") as answers,
        ):
            order = hashlib.sha256()
            for i, (turn, answer) in enumerate(
                zip(map(json.loads, f), map(json.loads, answers), strict=True)
            ):
                key = hashlib.sha256(f"R41:turn:{i}".encode()).hexdigest()
                if (
                    answer["index"] != i
                    or answer["binding"] != arm["protocolPin"]
                    or answer["id"] != key
                ):
                    raise ValueError("Unmatched Q75 reading")
                order.update((("\n" if i else "") + key).encode())
                n += 1
                value = answer["values"]
                if value is None:
                    continue
                if validate(value) is None:
                    raise ValueError("Invalid Q75 mark")
                valid += 1
                if value["need"] != "none":
                    x[turn[0], turn[1], tags.index(value["need"])] += 1
                    marked += 1
        if (n, valid) != (11919, arm["valid"]) or order.hexdigest() != lane.read(
            binding
        )["orderPin"]:
            raise ValueError("Turn roster differs from original reading")
        total = x.sum(axis=2, keepdims=True)
        x = np.divide(x, total, out=np.full_like(x, np.nan), where=total > 0)
        rec.update(
            turns=n,
            valid=valid,
            needMarked=marked,
            rolesWithoutNeed=int((total == 0).sum()),
            sourceReceiptPin=lane.pin(job / "done.json"),
        )
    controls = [
        np.column_stack(
            [play[:, 1 - j], outcomes[:, 2 + j], outcomes[:, 3 - j], outcomes[:, 4]]
        )
        for j in (0, 1)
    ]
    check()
    result = op.likeness(
        x[:, 0], x[:, 1], outcomes[:, 0], outcomes[:, 1], *controls, m=0.107, seed=41
    )
    return dict(
        rec,
        result=result,
        verdicts={"likeness_adds": op.verdict(result, "likeness_adds")},
        limit="Assigned priorities and a shared bargaining task limit the interpretation of likeness. Each role supplies one rating in this dialogue.",
    )


def standards(week, check, *, shuffle_controls=False, second_batch=False, halves=False):
    import op_cell_contrast as op
    from w39_rosters import staged
    from w39_source import SUPPORT
    from w39_week41_agreement import agreement

    test = lane.read(week / "week41/selftests/cell_contrast.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("Cell-contrast selftest failed")
    payload = week / "week41/inputs/paired-wave1/TP143.json"
    w = lane.read(payload)
    folder = week / "jobs/Q69"
    fin = lane.read(folder / "done.json")
    require_pin(folder / "input-binding.json", fin["sourceBinding"])
    src = lane.read(folder / "input-binding.json")
    if src["orderPin"] != w["orderPin"] or src["rows"] != 1104:
        raise ValueError("Wrong paired source")
    arm = fin["arms"]["B-r41_standards"]
    panels = folder / "B-r41_standards"
    require_pin(panels / "rows.jsonl", arm["rowsPin"])
    require_pin(panels / "protocol.json", arm["protocolPin"])
    full = staged(week, SUPPORT)
    ids = []
    left = []
    schema = lane.read(panels / "protocol.json")["schema"]["properties"]
    fields = sorted(schema)
    labels = {k: schema[k]["enum"] for k in fields}
    if (
        fields != w["fields"]
        or labels != w["choices"]
        or len(full) != 1104
        or len({z["writer"] for z in full}) != 1104
    ):
        raise ValueError("Unexpected support roster or answer schema")
    with (panels / "rows.jsonl").open(encoding="utf8") as f:
        for i, (row, item) in enumerate(zip(map(json.loads, f), full, strict=True)):
            if (
                row["index"] != i
                or row["id"] != item["id"]
                or row["binding"] != arm["protocolPin"]
            ):
                raise ValueError("Wrong Q69 answer order")
            ids.append(row["id"])
            val = row["values"]
            left.append(
                [labels[k].index(val[k]) if val is not None else -1 for k in fields]
            )
    if hashlib.sha256("\n".join(ids).encode()).hexdigest() != w["orderPin"]:
        raise ValueError("Unmatched Q69 source")
    b = np.asarray(left)
    other = np.asarray(w["rows"])
    y = np.asarray([r["measures"]["competence"] for r in full], float)
    if (
        b.shape != other.shape
        or b.shape != (1104, 3)
        or not np.all((y >= 1) & (y <= 7))
    ):
        raise ValueError("Paired outcome coverage differs")
    strata = np.zeros(len(y), int)
    writers = [r["writer"] for r in full]
    idx = np.unique(writers, return_inverse=True)[1]
    start = 200 if second_batch else 0
    rotated = np.stack(
        [
            np.random.default_rng([41, i]).permutation(y)
            for i in range(start, start + 200)
        ]
    )
    tables = {}
    boot = {}
    eligible = []
    arms = {}
    for j, k in enumerate(fields):
        g = agreement(b[:, j], other[:, j], labels[k])
        if g != w["gate"][k]:
            raise ValueError("Agreement does not reproduce")
        if g["passed"]:
            eligible.append(k)
        for role, values in (
            [("agreed", np.where(b[:, j] == other[:, j], b[:, j], -1))]
            if g["passed"]
            else [("B", b[:, j]), ("W", other[:, j])]
        ):
            key = k + "/" + role
            arms[key] = (values == 0, values == 1)
    if halves:
        parent = week / "cards/TP143-contrasts/result.json"
        controls = week / "cards/TP143-contrasts-shuffles/result.json"
        original, reference = lane.read(parent), lane.read(controls)
        key = "vs_bar/agreed"
        if (
            eligible != ["vs_bar"]
            or original["payloadPin"] != lane.pin(payload)
            or original["Breceipt"] != lane.pin(folder / "done.json")
            or original["operatorPin"] != test["sha256"]
            or reference["parentPin"] != lane.pin(parent)
            or reference["controls"][key]["higher"] != "met"
            or reference["controls"][key]["void"]
        ):
            raise ValueError(
                "The original paired fixed-standard comparison is ineligible"
            )
        positive, negative = arms[key]
        cell = original["tables"][key]
        if (int(positive.sum()), int(negative.sum())) != (
            cell["n_a"],
            cell["n_b"],
        ) or not np.isclose(
            y[positive].mean() - y[negative].mean(), cell["strat"], rtol=0, atol=1e-12
        ):
            raise ValueError("Original fixed-standard contrast differs")
        bits = np.array(
            [hashlib.sha256(writer.encode()).digest()[-1] & 1 for writer in writers]
        )
        panels = []
        for bit in (0, 1):
            check()
            keep = bits == bit
            ratings = y[keep]
            high, low = positive[keep], negative[keep]
            who = np.asarray(writers)[keep]
            strata_half = strata[keep]
            shuffled = np.stack(
                [
                    np.random.default_rng([41, i]).permutation(ratings)
                    for i in range(200)
                ]
            )
            fit = op.run(ratings, high, low, strata_half, who, y_rot=shuffled, seed=41)
            passed = 0
            for i, sample in enumerate(shuffled):
                check()
                control = op.run(sample, high, low, strata_half, who, seed=41 + i)
                passed += op.verdict(control, "higher")["word"] == "met"
            panels.append(
                {
                    "half": bit,
                    "people": len(who),
                    "cell": fit,
                    "shufflePasses": passed,
                    "higher": op.verdict(fit, "higher")["word"],
                }
            )
        return {
            "parentPin": lane.pin(parent),
            "controlsPin": lane.pin(controls),
            "operatorPin": test["sha256"],
            "panels": panels,
            "draws": 2000,
            "shuffles": 200,
            "limit": "Two halves of the same need-support sample. This tests the fixed-standard contrast only. The ranking of the three reference standards remains unresolved.",
        }
    if shuffle_controls:
        parent = week / "cards/TP143-contrasts/result.json"
        observed = lane.read(parent)
        if observed["operatorPin"] != test["sha256"] or observed[
            "payloadPin"
        ] != lane.pin(payload):
            raise ValueError("Shuffle controls differ from the observed panel")
        controls = {}
        if second_batch:
            initial_path = week / "cards/TP143-contrasts-shuffles/result.json"
            initial = lane.read(initial_path)
            if (
                initial["parentPin"] != lane.pin(parent)
                or initial["operatorPin"] != test["sha256"]
            ):
                raise ValueError(
                    "First shuffle batch differs from the observed comparison"
                )
        for key, (high, low) in arms.items():
            if second_batch and not (10 <= initial["controls"][key]["passes"] <= 20):
                continue
            check()
            draws = []
            for i, ratings in enumerate(rotated, start=start):
                check()
                result = op.run(ratings, high, low, strata, writers, seed=41 + i)
                draws.append((result["strat"], op.verdict(result, "higher")["word"]))
            estimates = [v for v, _ in draws if v is not None]
            passes = sum(word == "met" for _, word in draws)
            margin = (
                2.8 * float(np.std(estimates, ddof=1))
                if len(estimates) == 200
                else None
            )
            real = observed["tables"][key]
            if second_batch:
                if len(estimates) != 200 or initial["controls"][key]["finite"] != 200:
                    raise ValueError("Incomplete extra permutation batch")
                first = initial["controls"][key]["passes"]
                controls[key] = {
                    "original": first,
                    "second": passes,
                    "combined": first + passes,
                    "combinedDraws": 400,
                    "originalMargin": initial["controls"][key]["margin"],
                }
                continue
            if margin is not None and not np.allclose(
                np.quantile(estimates, [0.025, 0.975]),
                [real["band_lo"], real["band_hi"]],
            ):
                raise ValueError("Permutation band differs from the filed result")
            controls[key] = {
                "margin": margin,
                "passes": passes,
                "draws": len(draws),
                "finite": len(estimates),
                "void": passes > 20 or margin is None or real["void"],
                "higher": op.verdict(real, "higher")["word"],
                "belowMargin": op.verdict(real, "no_higher", m=margin)["word"],
            }
        return {
            "parentPin": lane.pin(parent),
            "controls": controls,
            "operatorPin": test["sha256"],
            **(
                {
                    "firstBatchPin": lane.pin(initial_path),
                    "permutationRange": [200, 399],
                }
                if second_batch
                else {}
            ),
        }
    for key, (high, low) in arms.items():
        check()
        t = op.run(y, high, low, strata, writers, y_rot=rotated, seed=41)
        rng = np.random.default_rng(41)
        # Same one-writer cluster resamples as the supplied operator for every contrast.
        moments = np.zeros((len(y), 4))
        moments[idx] = np.stack((y * high, high, y * low, low), axis=1)
        samples = []
        for _ in range(20):
            sums = op._boot_counts(rng, len(y), 100) @ moments
            with np.errstate(invalid="ignore", divide="ignore"):
                samples.extend(sums[:, 0] / sums[:, 1] - sums[:, 2] / sums[:, 3])
        samples = np.asarray(samples)
        boot[key] = samples
        if t["strat_lo"] is not None and not np.allclose(
            np.nanquantile(samples, [0.025, 0.975]), [t["strat_lo"], t["strat_hi"]]
        ):
            raise ValueError("Shared bootstrap did not reproduce contrast interval")
        tables[key] = t
    # Use all other panels as purely descriptive reader-specific comparisons.
    diffs = {}
    for role in ("B", "W"):
        for j, k in enumerate(fields):
            for l in fields[j + 1 :]:
                a = k + ("/agreed" if k in eligible else "/" + role)
                c = l + ("/agreed" if l in eligible else "/" + role)
                if tables[a]["void"] or tables[c]["void"]:
                    diffs[role + "/" + k + "-" + l] = {
                        "estimate": None,
                        "interval": None,
                        "void": True,
                    }
                    continue
                diff = boot[a] - boot[c]
                diffs[role + "/" + k + "-" + l] = {
                    "estimate": tables[a]["strat"] - tables[c]["strat"],
                    "interval": np.nanquantile(diff, [0.025, 0.975]).tolist(),
                    "void": False,
                }
    return {
        "rows": len(y),
        "eligible": eligible,
        "operatorPin": test["sha256"],
        "Breceipt": lane.pin(folder / "done.json"),
        "Wreceipt": w["Wreceipt"],
        "payloadPin": lane.pin(payload),
        "tables": tables,
        "pairedDifferences": diffs,
        "shuffles": 200,
        "writerDraws": 2000,
        "limit": "Only passing reference fields qualify for a paired reading. The other field contrasts and their differences are descriptive. A one-episode rating cannot establish the direction of influence.",
    }
