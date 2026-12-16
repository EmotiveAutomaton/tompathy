"""Round 42 registered CPU measurements using the immutable operators and original panels."""

import csv
import json
import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40_gpu import hash_ids
from w39_week42 import BUNDLE_PIN


def qualified(week, name):
    import importlib

    rec = lane.read(week / "cards/TP167-selftests/result.json")
    module = importlib.import_module("op_" + name)
    file = week / "bundle42/ops" / ("op_" + name + ".py")
    proof = rec["operators"][name]
    require_pin(file, proof["sha256"])
    if (
        not proof["passed"]
        or rec["bundlePin"] != BUNDLE_PIN
        or Path(module.__file__).resolve() != file.resolve()
    ):
        raise ValueError("Operator selftest or provenance failed: " + name)
    return module


def gate(week, check):
    from w39_week41_agreement import agreement
    from w39_week42_delivery import codes
    from w39_week42_gpu import BATTLE

    codes(week, "G48", check)
    panels, provenance, inputs = [], {}, []
    for job in ("Q78", "G48"):
        root = week / "week42/inputs/pilot" / job
        m = lane.read(root / "manifest.json")
        require_pin(root / "codes.jsonl", m["codesPin"])
        with (root / "codes.jsonl").open(encoding="utf8") as f:
            rows = list(map(json.loads, f))
        ids = [r["id"] for r in rows]
        if (
            m["job"] != job
            or m["fields"] != list(BATTLE)
            or len(set(ids)) != 600
            or len(ids) != 600
            or hash_ids(ids) != m["input"]["orderPin"]
            or any(set(r) != {"id", *BATTLE} for r in rows)
        ):
            raise ValueError("Pilot panel lost its declared scope or source order")
        inputs.append(m["input"])
        provenance[job] = m["sourceReceiptPin"]
        panels.append(rows)
    if inputs[0] != inputs[1] or [r["id"] for r in panels[0]] != [
        r["id"] for r in panels[1]
    ]:
        raise ValueError("The two readers rated different blinded sides")
    prior = {
        "compliment": 0.4908,
        "says_right": 0.1891,
        "finished": 0.2673,
        "warm": 0.6827,
    }
    fields = {}
    for k in BATTLE:
        b, w = [
            np.asarray([{None: -1, "no": 0, "yes": 1}[r[k]] for r in p]) for p in panels
        ]
        x = agreement(b, w, ["no", "yes"])
        yes = [int(np.sum(a == 1)) for a in (b, w)]
        fields[k] = {
            "kappa": x["kappa"],
            "paired": x["paired"],
            "BbyW": x["BbyW"],
            "readerYes": yes,
            "missing": [x["Bmissing"], x["Wmissing"]],
            "priorKappa": prior.get(k),
            "eligible": min(yes) >= 30 and x["passed"],
            "role": "primary"
            if k in ("compliment", "says_right", "finished")
            else ("covariate" if k == "warm" else "descriptive"),
        }
    return {
        "fields": fields,
        "orderPin": inputs[0]["orderPin"],
        "sourcePins": provenance,
        "battles": 300,
        "answers": 600,
        "kappaMinimum": 0.60,
        "yesMinimumEach": 30,
        "opened": [
            k for k, x in fields.items() if x["role"] == "primary" and x["eligible"]
        ],
        "warmCovariate": fields["warm"]["eligible"],
    }


def old_panels(week, source):
    from w39_event import FEATURES, GEN, B, W
    from w39_rosters import copied, staged
    from w39_source import SUPPORT, WAVES

    if source == "events":
        p = week / "copies/events.json"
        proof = lane.read(p)
        require_pin(p.with_suffix(".npz"), proof["pin"])
        if proof["generation"] != GEN or proof["readerSources"] != [B, W]:
            raise ValueError("Historical event appraisal sources differ")
        with np.load(p.with_suffix(".npz"), allow_pickle=False) as f:
            return f["writer"], f["id"], f["B"], f["W"], {"eventPanel": lane.pin(p)}
    slug = {"support": SUPPORT, "waves-events": WAVES}[source]
    holdings = copied(week, slug) if os.name == "nt" else staged(week, slug)
    rows = [r for r in holdings if source == "support" or r["kind"] == "event"]
    ids = [r["id"] for r in rows]
    if os.name == "nt":
        dest = (
            week
            / "week42/inputs/rosters"
            / ("people-support" if source == "support" else "people-waves")
        )
        meta = lane.read(dest / "manifest.json")
        require_pin(dest / "roster.jsonl", meta["sha256"])
        with (dest / "roster.jsonl").open(encoding="utf8") as f:
            rows = list(map(json.loads, f))
        if (
            meta["scope"] != "T3"
            or meta["orderPin"] != hash_ids(ids)
            or [r["id"] for r in rows] != ids
            or any(set(r) != {"id", "writer"} for r in rows)
        ):
            raise ValueError(
                "Transferred writer keys do not align with the original texts"
            )
    who = np.array([r["writer"] for r in rows])
    arrays, pins = [], {}
    for job, role in (("Q41", "B"), ("G22", "W")):
        if job == "Q41" and os.name == "nt":
            label = "Q41-support" if source == "support" else "Q41-waves"
            root = week / "week42/inputs/appraisals" / label
            m = lane.read(root / "manifest.json")
            require_pin(root / "codes.jsonl", m["codesPin"])
            if (
                m["job"] != label
                or m["fields"] != list(FEATURES)
                or m["orderPin"] != hash_ids(ids)
                or m["rows"] != len(ids)
            ):
                raise ValueError("Transferred historical panel has another roster")
            with (root / "codes.jsonl").open(encoding="utf8") as f:
                codes = list(map(json.loads, f))
            if [r["id"] for r in codes] != ids or any(
                set(r) != {"id", *FEATURES} for r in codes
            ):
                raise ValueError("Transferred source keys differ")
            arrays.append(
                np.asarray([[r[k] for k in FEATURES] for r in codes], dtype=float)
            )
            pins[job] = m["sourceReceiptPin"]
            continue
        directory = week / "jobs" / job / slug
        manifest = lane.read(directory / "done.json")
        require_pin(directory / "rows.jsonl", manifest["rowsPin"])
        with (directory / "rows.jsonl").open(encoding="utf8") as f:
            ordered = list(map(json.loads, f))
        if [r["id"] for r in ordered] != ids:
            raise ValueError("Original appraisal and source orders differ")
        values = [r["values"][role + "-features"] for r in ordered]
        arrays.append(
            np.array(
                [v if v is not None else [np.nan] * len(FEATURES) for v in values],
                float,
            )
        )
        pins[job] = lane.pin(directory / "done.json")
    return who, np.asarray(ids), *arrays, pins


def agreement_stats(people, first, second):
    from w39_event import FEATURES

    pos, neg = FEATURES.index("pleasantness"), FEATURES.index("unpleasantness")
    if first.shape != second.shape or first.shape != (len(people), 8):
        raise ValueError("Expected the two registered eight-field panels")
    a, b = (x[:, pos] - x[:, neg] for x in (first, second))
    ok = np.isfinite(a) & np.isfinite(b)
    if any((abs(x[ok]) > 4).any() for x in (a, b)):
        raise ValueError("Signed valence outside the registered range")
    group, idx = np.unique(people[ok], return_inverse=True)
    if not len(group):
        return {"writers": 0, "texts": 0, "writerPearson": None, "textPearson": None}
    means = [np.bincount(idx, weights=x[ok]) / np.bincount(idx) for x in (a, b)]

    def corr(x, y):
        return float(np.corrcoef(x, y)[0, 1]) if min(np.std(x), np.std(y)) > 0 else None

    return {
        "writers": len(group),
        "texts": int(ok.sum()),
        "writerPearson": corr(*means),
        "textPearson": corr(a[ok], b[ok]),
        "writerMeans": [float(x.mean()) for x in means],
        "writerSD": [float(x.std()) for x in means],
    }


def calibrate_shape(week, dest, source, shape, stats, pins, check):
    from w39_cpu import guarded_child

    core = {
        "shape": shape,
        "agreement": stats,
        "sourcePins": pins,
        "bundlePin": BUNDLE_PIN,
    }
    agree = stats["writerPearson"]
    if stats["writers"] < 100 or agree is None or agree <= 0:
        return dict(core, state="correction unavailable")
    table = dest / (source + ".tsv")
    rec = dest / (source + ".json")
    if rec.exists():
        prior = lane.read(rec)
        require_pin(table, prior["tablePin"])
        if prior["binding"] != core:
            raise ValueError("Saved calibration refers to another panel")
    else:
        tmp = table.with_suffix(".partial")
        # Invoke the supplied script unchanged with its own 12 cells and 20 worlds per cell.
        env = {
            **os.environ,
            "PF_SHAPES": str(shape),
            "PF_REL": repr(agree),
            "PF_PROCS": "1",
            "PF_OUT": str(tmp),
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        cmd = [sys.executable, "-B", str(week / "bundle42/pf_lead.py")]
        if guarded_child(cmd, check, env=env):
            raise RuntimeError("Calibration did not finish: " + source)
        tmp.replace(table)
        lane.write(rec, {"binding": core, "tablePin": lane.pin(table)})
    with table.open(encoding="utf8") as f:
        cells = list(
            csv.DictReader((s for s in f if not s.startswith("#")), delimiter="\t")
        )
    if len(cells) != 12 or any(
        int(r["n"]) != shape or int(r["N_REP"]) != 20 for r in cells
    ):
        raise ValueError("Incomplete supplied calibration table")
    return dict(core, state="complete", tablePin=lane.pin(table), cells=cells)


def calibration(week, check):
    qualified(week, "lead")
    dest = week / "cards/TP163-cal"
    results = {}
    for source, shape in (("waves-events", 511), ("support", 1104), ("events", 2379)):
        check()
        who, ids, b, w, pins = old_panels(week, source)
        stats = agreement_stats(who, b, w)
        if len(set(who)) != shape or len(set(ids)) != len(ids):
            raise ValueError("Calibration source membership differs: " + source)
        results[source] = calibrate_shape(week, dest, source, shape, stats, pins, check)
    return {
        "sources": results,
        "operatorPin": lane.pin(week / "bundle42/ops/op_lead.py"),
        "simulationPin": lane.pin(week / "bundle42/pf_lead.py"),
        "worldsPerCell": 20,
    }


def work(week, name, check):
    if name in ("TP169-TP171-waves-adds", "TP168-TP171-waves", "TP168-TP171-coso", "TP168-coso-prompts"):
        from w39_week42_paired_extension import measure

        return measure(week, name, check)
    if name in ("TP171-coso-comparisons", "TP171-waves-comparisons", "TP168-TP163-TP94h"):
        from w39_week42_paired_extension import measure

        return measure(week, name, check)
    if name in ("TP171-chat-transfer", "TP171-chat-event-keys"):
        from w39_week42_chat_transfer import measure

        return measure(week, name, check)
    if name == "TP163-TP114-a":
        from w39_week42_masked_keys import tally

        return tally(week, check)
    if name == "TP160-talk-coverage":
        from w39_week42_talk_coverage import measure

        return measure(week, check)
    if name in ("TP164-TP94a", "TP164-TP94b", "TP164-TP104a"):
        from w39_week42_worry_bands import measure

        return measure(week, name, check)
    if name in ("TP163-TP114-b-events", "TP164-TP114-b-events", "TP164-TP114-b-events-adj",
                "TP163-TP114-b-stories", "TP164-TP114-b-stories", "TP164-TP114-b-stories-adj"):
        from w39_week42_masked_keys import measure

        return measure(week, name, check)
    if name == "TP164-TP94h":
        from w39_week42_impact_controls import measure

        return measure(week, name, check)
    if name in ("TP168-TP163-TP94a", "TP168-TP163-TP94b"):
        from w39_week42_worry_halves import measure

        return measure(week, name, check)
    if name in ("TP163-TP97a", "TP164-TP97a", "TP168-TP163-TP97a"):
        from w39_week42_social_pairs import measure

        return measure(week, name, check)
    if name in ("TP163-TP92a", "TP163-TP92b", "TP163-TP119-support", "TP164-TP92b"):
        from w39_week42_support_pairs import measure

        return measure(week, name, check)
    if name in ("TP163-TP100-events", "TP164-TP100-events", "TP164-TP100-events-adj",
                "TP163-TP100-stories", "TP164-TP100-stories", "TP164-TP100-stories-adj"):
        from w39_week42_key_adjustment import measure

        return measure(week, name, check)
    if name == "TP162-gate":
        return gate(week, check)
    if name in ("TP162-fit-5000", "TP162-fit-20000"):
        from w39_week42_votes import measure

        return measure(week, name, check)
    if name == "TP163-cal":
        return calibration(week, check)
    if name == "TP163-TP95":
        from w39_week42_event_plain import measure

        return measure(week, check)
    if name == "TP164-TP95":
        from w39_week42_event_shuffles import measure

        return measure(week, check)
    if name == "TP168-TP163-TP95":
        from w39_week42_event_halves import measure

        return measure(week, check)
    if name == "TP169-TP168-TP95-adds":
        from w39_week42_event_repeat import measure

        return measure(week, check)
    if name in ("TP168-TP160-events", "TP168-TP160-talk-early", "TP168-TP160-talk",
                "TP168-TP160-negotiation", "TP168-TP160-forum", "TP168-TP160-coso",
                "TP168-TP160-support", "TP168-TP160-waves"):
        from w39_week42_event_forecast_halves import measure

        return measure(week, name, check)
    if name.startswith(("TP172-negotiation-", "TP172-forum-", "TP172-coso-", "TP172-stories-",
                        "TP172-talk-")) and name.endswith(("-two-valences", "-eight-fields")):
        from w39_week42_negotiation_grid import measure

        return measure(week, name, check)
    if name in ("TP163-TP94h", "TP163-TP104a"):
        from w39_week42_parent_pairs import measure

        return measure(week, name, check)
    if name in ("TP163-TP94a", "TP163-TP94b", "TP171-waves-levels-B", "TP171-waves-levels-mean",
                "TP171-waves-changes-B", "TP171-waves-changes-mean"):
        from w39_week42_wave_pairs import measure

        return measure(week, name, check)
    if name in ("TP163-TP94g", "TP164-TP94g"):
        from w39_week42_concerns import measure

        return measure(week, name, check)
    if name == "TP163-TP119-waves":
        from w39_week42_wave_residual import measure

        return measure(week, check)
    if name == "TP163-TP104b":
        from w39_week42_surprise import measure

        return measure(week, check)
    if name in ("TP164-TP104b", "TP164-TP104b-adj"):
        from w39_week42_surprise import rotations

        return rotations(week, name, check)
    if name == "TP163-TP97b":
        from w39_week42_contrasts import measure

        return measure(week, check)
    if name in ("TP164-TP97b", "TP164-TP97b-adj"):
        from w39_week42_time_bands import measure

        return measure(week, name, check)
    if name in ("TP163-TP97d", "TP164-TP97d", "TP164-TP97d-adj"):
        from w39_week42_seasons import measure

        return measure(week, name, check)
    if name in ("TP163-TP102c-events", "TP163-TP102c-chat"):
        from w39_week42_named_loss import measure

        return measure(week, name, check)
    if name == "TP171-chat-named-loss":
        from w39_week42_chat_second import measure

        return measure(week, name, check)
    if name in ("TP164-TP102c-events", "TP164-TP102c-events-adj",
                "TP164-TP102c-chat", "TP164-TP102c-chat-adj"):
        from w39_week42_loss_bands import measure

        return measure(week, name, check)
    if name == "TP160-agree":
        from w39_week42_lead import agreement_table

        return agreement_table(week, check)
    if name in ("TP160-cal-stories", "TP160-cal-coso", "TP160-cal-negotiation", "TP160-cal-forum", "TP160-cal-talk", "TP163-cal-waves"):
        from w39_week42_lead import new_calibration

        return new_calibration(week, name, check)
    if name in (
        "TP160-events",
        "TP160-stories",
        "TP160-coso",
        "TP160-negotiation",
        "TP160-support",
        "TP160-waves",
        "TP160-forum",
        "TP160-talk-early",
        "TP160-talk",
        "TP160-talk-missing",
        "TP171-stories",
        "TP171-coso-forecasts",
        "TP171-negotiation",
        "TP171-forum",
    ):
        from w39_week42_lead import measure

        return measure(week, name, check)
    if name.startswith(("TP161-", "TP172-TP161-")) or name == "TP168-TP161-writer":
        from w39_week42_blocks import measure

        return measure(week, name, check)
    raise ValueError("No bound measurement for " + name)
