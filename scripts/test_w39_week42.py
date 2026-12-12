import hashlib
import json
from pathlib import Path

import numpy as np
import pytest
import w39_rosters
import word_table_lane as lane
from w39_event import FEATURES
from w39_leg40_gpu import hash_ids
from w39_source import WAVES
from w39_week42_battles import GATE_PIN, PILOT_PINS, protocol
from w39_week42_cards import old_panels
from w39_week42_delivery import appraisal_slice


def test_checkpoint_exports_only_durable_appraisal_codes(tmp_path):
    folder = tmp_path / "jobs/G49/W-features"
    folder.mkdir(parents=True)
    ids = [hashlib.sha256(key).hexdigest() for key in (b"first", b"second")]
    source_order = hash_ids(ids)
    fields = list(lane.core.FEATURES)
    lane.write(folder.parent / "input-binding.json", {"orderPin": source_order})
    lane.write(
        folder / "protocol.json",
        {"schema": {"required": fields}, "inputPin": source_order},
    )
    binding = lane.pin(folder / "protocol.json")
    lane.write(folder / "progress.json", {"rows": 2})
    for i, values in enumerate(([3] * 8, None)):
        lane.append(
            folder / "rows.jsonl",
            {
                "index": i,
                "binding": binding,
                "id": ids[i],
                "values": values,
                "text": "synthetic private field",
                "responseHash": "synthetic",
            },
        )
    with (folder / "rows.jsonl").open("ab") as stream:
        stream.write(b'{"unfinished"')
    appraisal_slice(tmp_path, "G49", 0, 2, lambda: None)
    output = tmp_path / "week42/inputs/appraisals/G49/0-2/codes.jsonl"
    rows = [json.loads(line) for line in output.read_bytes().splitlines()]
    assert rows == [
        {"id": ids[0], **dict.fromkeys(fields, 3)},
        {"id": ids[1], **dict.fromkeys(fields)},
    ]
    with pytest.raises(ValueError, match="checkpoint"):
        appraisal_slice(tmp_path, "G49", 0, 3, lambda: None)
    lane.write(folder.parent / "input-binding.json", {"orderPin": hash_ids(ids[::-1])})
    with pytest.raises(ValueError, match="roster"):
        appraisal_slice(tmp_path, "G49", 0, 2, lambda: None)


def test_missing_impact_keeps_a_rated_event_in_calibration(tmp_path, monkeypatch):
    sources = [
        {"id": "a", "writer": "one", "kind": "event", "impact": 3},
        {"id": "b", "writer": "two", "kind": "event", "impact": None},
        {"id": "c", "writer": "one", "kind": "long", "impact": 3},
    ]
    monkeypatch.setattr(w39_rosters, "copied", lambda week, source: sources)
    monkeypatch.setattr(w39_rosters, "staged", lambda week, source: sources)
    ids = ["a", "b"]
    for job, role in (("Q41", "B"), ("G22", "W")):
        path = tmp_path / "jobs" / job / WAVES
        path.mkdir(parents=True)
        for key in ids:
            lane.append(
                path / "rows.jsonl",
                {"id": key, "values": {role + "-features": [4] * 8}},
            )
        lane.write(path / "done.json", {"rowsPin": lane.pin(path / "rows.jsonl")})
    dest = tmp_path / "week42/inputs/rosters/people-waves"
    dest.mkdir(parents=True)
    for row in sources[:2]:
        lane.append(dest / "roster.jsonl", {"id": row["id"], "writer": row["writer"]})
    lane.write(
        dest / "manifest.json",
        {
            "scope": "T3",
            "sha256": lane.pin(dest / "roster.jsonl"),
            "orderPin": hash_ids(ids),
        },
    )
    dest = tmp_path / "week42/inputs/appraisals/Q41-waves"
    dest.mkdir(parents=True)
    for key in ids:
        lane.append(dest / "codes.jsonl", {"id": key, **dict.fromkeys(FEATURES, 4)})
    lane.write(
        dest / "manifest.json",
        {
            "job": "Q41-waves",
            "rows": 2,
            "fields": list(FEATURES),
            "orderPin": hash_ids(ids),
            "sourceReceiptPin": lane.pin(tmp_path / "jobs/Q41" / WAVES / "done.json"),
            "codesPin": lane.pin(dest / "codes.jsonl"),
        },
    )
    writers, keys, first, second, _ = old_panels(tmp_path, "waves-events")
    assert writers.tolist() == ["one", "two"] and keys.tolist() == ids
    assert first.shape == second.shape == (2, 8)
    np.testing.assert_array_equal(first, second)


def test_expansion_matches_landed_primary_gate_and_pilots():
    root = Path(__file__).resolve().parents[1]
    result = lane.read(root / "docs/exchange/r42/block-03/results/TP162-gate.json")
    assert result["sourceReceiptPin"] == GATE_PIN
    aggregate = result["aggregate"]
    assert aggregate["sourcePins"] == {"Q78": PILOT_PINS["B"], "G48": PILOT_PINS["W"]}
    primaries = [
        k
        for k, v in aggregate["fields"].items()
        if v["eligible"] and v["role"] == "primary"
    ]
    _, schema, parse = protocol("r42_finished")
    assert schema["required"] == primaries == ["finished"]
    assert parse({"finished": "yes"}) == {"finished": "yes"}
    assert parse({"finished": "yes", "warm": "no"}) is None
    assert protocol("r42_learn")[1]["required"] == ["wants_to_learn"]


def test_slices_require_an_unbroken_source_order(tmp_path):
    from w39_week42_lead import answer_panel

    keys = [hashlib.sha256(x).hexdigest() for x in (b"a", b"b")]
    job = "G49"
    for i, key in enumerate(keys):
        folder = tmp_path / "week42/inputs/appraisals" / job / str(i)
        folder.mkdir(parents=True)
        lane.append(
            folder / "codes.jsonl",
            {"id": key, **dict.fromkeys(FEATURES, 4 if i == 0 else None)},
        )
        lane.write(
            folder / "manifest.json",
            {
                "job": job,
                "fields": list(FEATURES),
                "start": i,
                "stop": i + 1,
                "protocolPin": "same",
                "codesPin": lane.pin(folder / "codes.jsonl"),
                "sourceOrderPin": hash_ids(keys),
                "orderPin": hash_ids([key]),
            },
        )
    ratings, manifests = answer_panel(tmp_path, job, 2)
    assert (
        list(ratings) == keys and ratings[keys[1]] == [None] * 8 and len(manifests) == 2
    )
    dest = folder / "manifest.json"
    data = lane.read(dest)
    lane.write(dest, {**data, "protocolPin": "new"})
    with pytest.raises(ValueError, match="mixed"):
        answer_panel(tmp_path, job, 2)
    lane.write(dest, {**data, "start": 2})
    with pytest.raises(ValueError, match="Gapped"):
        answer_panel(tmp_path, job, 2)


def test_third_false_kept_blocks_calibration_but_second_does_not():
    from w39_week42_lead import claim_word

    class FixedOperator:
        @staticmethod
        def word(result, m, mc):
            return {"word": "kept", "reason": "clear corrected interval"}

        @staticmethod
        def verdict(result, kind, m=None):
            return {"verdict": "undecided"}

    cells = [
        {"cell": c, "kept": 0, "N_REP": 20, "m_corr": ".03", "m_leads": ".04"}
        for c in ("SAME", "CLEANER", "LENGTH", "NOTHING")
    ]
    data = {"state": "complete", "cells": cells}
    cells[0]["kept"] = 0.1
    assert claim_word(FixedOperator, None, None, data)["forClaim"] == "kept"
    cells[0]["kept"] = 0.15
    rule = claim_word(FixedOperator, None, None, data)
    assert rule["operator"]["word"] == "kept" and rule["forClaim"] == "undecided"


def test_writer_halves_do_not_depend_on_input_order():
    from w39_week42_blocks import writer_halves

    keys = ["alpha", "beta", "gamma", "delta", "epsilon"]
    half = writer_halves(keys)
    np.testing.assert_array_equal(half[::-1], writer_halves(keys[::-1]))
    assert sorted(np.bincount(half).tolist()) == [2, 3]
    with pytest.raises(ValueError, match="distinct"):
        writer_halves(["a", "a"])


def test_historical_verdict_requires_the_same_reader_sources_and_agreement():
    from w39_week42_lead import finish_with_calibration

    agreement = {"writerPearson": 0.8, "texts": 20, "writers": 12}
    measurement = {
        "unit": "TP160-support", "primary": "both-16", "panels": {}, "pins": {},
        "readerAgreement": {"shape": 12, "sourcePins": {"Q41": "a", "G22": "b"}, "agreement": agreement},
    }
    entry = dict(measurement["readerAgreement"], state="correction unavailable")
    result = finish_with_calibration(None, measurement, entry, "receipt")
    assert result["pins"]["calibration"] == "receipt" and "calibration" not in measurement
    with pytest.raises(ValueError, match="different reader panels"):
        finish_with_calibration(None, measurement, dict(entry, sourcePins={"Q41": "x"}), "receipt")
    with pytest.raises(ValueError, match="agreement differs"):
        finish_with_calibration(None, measurement, dict(entry, agreement=dict(agreement, writerPearson=0.81)), "receipt")


def test_vote_layout_and_rarity_margin():
    from w39_week42_votes import layout, margin_for

    x, n = layout(
        [
            "# Two ideas\n- **First** item\n2. __Second__ item",
            "I’m sorry, but I cannot provide that.",
        ]
    )
    assert x[1:] == [1, 2, 2, 1] and np.isclose(x[0], np.log(n))
    assert layout(["You said that I cannot provide it."])[0][-1] == 0
    assert not np.isfinite(layout(None)[1])
    assert margin_for(5000, 0.075) == 0.404 and margin_for(5000, 0.1) == 0.374
    assert margin_for(20000, 0.05) == 0.413 and margin_for(20000, 0.1) == 0.187


def test_vote_ledger_refuses_a_reversed_side(tmp_path):
    from w39_week42_votes import read_arm

    ids = ["opaque-a", "opaque-b"]
    lane.write(
        tmp_path / "protocol.json",
        {"inputPin": hash_ids(ids), "schema": {"required": ["finished"]}},
    )
    binding = lane.pin(tmp_path / "protocol.json")
    for i, key in enumerate(ids):
        lane.append(
            tmp_path / "rows.jsonl",
            {
                "id": key,
                "index": i,
                "binding": binding,
                "values": {"finished": "yes"} if i == 0 else None,
            },
        )
    done = {
        "rows": 2,
        "valid": 1,
        "protocolPin": binding,
        "rowsPin": lane.pin(tmp_path / "rows.jsonl"),
    }
    lane.write(tmp_path / "done.json", done)
    values = read_arm(tmp_path, done, ids, "finished")
    assert values[0] == 1 and np.isnan(values[1])
    with pytest.raises(ValueError, match="order"):
        read_arm(tmp_path, done, ids[::-1], "finished")


def test_parent_pair_forms_preserve_grouping_missingness_and_saved_work(tmp_path, monkeypatch):
    from types import SimpleNamespace

    import w39_week42_parent_pairs as pairs

    operator = tmp_path / "bundle42/ops/op_lead.py"
    operator.parent.mkdir(parents=True)
    operator.write_text("constructed operator")
    (operator.parent.parent / "pf_lead.py").write_text("constructed simulation")
    (tmp_path / "cards/TP163-TP94h").mkdir(parents=True)
    y = np.array([1., 2., np.nan, 4.])
    reading = np.array([1., 2., 3., 4.])
    plain = np.array([[2., -1.], [3., np.nan], [4., 1.], [5., 2.]])
    group = np.array(["a", "a", "b", "b"])
    calls = []

    def run(target, x, features, **kwargs):
        calls.append((target.copy(), x.copy(), features.copy(), kwargs))
        return {"constructed": True}

    mock = SimpleNamespace(__file__=str(operator), _spear=lambda a, b: 1., run=run)
    monkeypatch.setattr(pairs, "qualified", lambda week, kind: mock)
    source = (y, {"B-pleasantness": reading, "PLAY-minus-SADNESS": reading}, plain,
              group, {"B-pleasantness": .9, "PLAY-minus-SADNESS": 1.},
              {"agreement": {"textPearson": .8}}, "TP163-cal", "waves-events", {"parent": "old"})
    monkeypatch.setattr(pairs, "inputs", lambda *args: source)
    result = pairs.fit(tmp_path, "TP163-TP94h", lambda: None)
    assert len(calls) == 3 and [v[2].shape[1] for v in calls] == [1, 1, 2]
    assert [v[3]["rel_b"] for v in calls] == [[1.], [1.], [1., .8]]
    for target, _, _, kwargs in calls:
        np.testing.assert_array_equal(target, [1., 2., 4.])
        np.testing.assert_array_equal(kwargs["group"], ["a", "a", "b"])
    assert np.isnan(calls[-1][2][1, 1])
    assert result["pairs"]["B-pleasantness"]["replay"]["matches"] is False
    assert result["pairs"]["B-pleasantness"]["registered"] == "length"
    assert result["pairs"]["PLAY-minus-SADNESS"]["plainObserved"] == [3, 2]
    assert pairs.fit(tmp_path, "TP163-TP94h", lambda: None) == result
    assert len(calls) == 3
    source[-1]["parent"] = "changed"
    with pytest.raises(ValueError, match="different inputs"):
        pairs.fit(tmp_path, "TP163-TP94h", lambda: None)


def test_signed_appraisal_uses_the_original_field_order():
    from w39_week42_parent_pairs import signed

    ratings = np.zeros((2, len(FEATURES)))
    ratings[:, FEATURES.index("pleasantness")] = [5, np.nan]
    ratings[:, FEATURES.index("unpleasantness")] = [2, np.nan]
    assert signed(ratings)[0] == 3 and np.isnan(signed(ratings)[1])


def test_event_halves_keep_repeated_writers_and_are_order_independent():
    import hashlib

    from w39_week42_event_plain import half_mask

    people = np.array(["c", "a", "c", "e", "b", "a", "d"])
    independent = sorted(set(people), key=lambda k: hashlib.sha256(("R42:half:" + k).encode()).hexdigest())
    expected = np.array([p in independent[:2] for p in people])
    np.testing.assert_array_equal(half_mask(people, 0), expected)
    np.testing.assert_array_equal(half_mask(people, 1), ~expected)
    np.testing.assert_array_equal(half_mask(people[::-1], 0)[::-1], expected)
    assert half_mask(people, None).all()
    with pytest.raises(ValueError, match="half"):
        half_mask(people, 2)


def test_event_checkpoint_writes_both_new_halves_and_preserves_existing_form(tmp_path):
    from w39_week42_event_plain import checkpoint_folder

    for h in (0, 1):
        unit = f"TP168-TP163-TP95/half-{h}"
        folder = checkpoint_folder(tmp_path, unit)
        saved = folder / "B-pleasantness-length.json"
        lane.write(saved, {"half": h})
        assert checkpoint_folder(tmp_path, unit) == folder
        assert lane.read(saved) == {"half": h}


def test_talk_prefix_changes_only_pleasantness_and_checks_original_speakers():
    from w39_week42_forecasts import talk_plain

    def row(key, person, text):
        return {"id": key, "writer": person, "text": text}

    def rating(pos, neg):
        v = [3] * len(FEATURES)
        v[FEATURES.index("pleasantness")], v[FEATURES.index("unpleasantness")] = pos, neg
        return v

    first = [row("x", "a", ""), row("y", "b", "one two three")]
    rest = [row("z", "a", "four five"), row("w", "b", "six")]
    ratings = {"x": rating(4, 2), "y": [None] * 8}
    tail = {"z": rating(1, 3), "w": rating(5, 2)}
    who = np.array([1, 0, 1, 0])
    words = np.array([1, 2, 3, 0])
    early = talk_plain(first, rest, ratings, None, who, words)
    full = talk_plain(first, rest, ratings, tail, who, words)
    np.testing.assert_allclose(early[:, 0], np.log([2, 3]) / 2)
    np.testing.assert_array_equal(early[:, 0], full[:, 0])
    np.testing.assert_allclose(early[:, 1], [2, np.nan])
    np.testing.assert_allclose(full[:, 1], [0, 3])
    with pytest.raises(ValueError, match="speaker groups"):
        talk_plain(first, rest, ratings, None, 1 - who, words)
    with pytest.raises(ValueError, match="order"):
        talk_plain(first, rest, dict(reversed(ratings.items())), None, who, words)


def test_plain_adjustment_preserves_group_signal_and_has_an_independent_build():
    from sklearn.linear_model import LinearRegression
    from w39_week42_contrasts import adjust, folds

    rng = np.random.default_rng(23)
    people = np.repeat(np.arange(120), 2)
    group = np.tile([False, True], 120)
    x = rng.normal(size=(240, 2))
    y = x @ [2., -3.] + group * 5. + 7.
    a, fold = adjust(y, x, group, people)
    np.testing.assert_allclose(a, group * 5. + 7., atol=1e-12)
    np.testing.assert_array_equal(folds(people[::-1]), fold[::-1])
    independent = np.empty(len(y))
    for k in range(4):
        train, test = fold != k, fold == k
        model = LinearRegression().fit(np.column_stack((group[train], x[train])), y[train])
        independent[test] = y[test] - x[test] @ model.coef_[1:]
    np.testing.assert_allclose(a, independent, atol=1e-12)
    altered = y.copy()
    altered[fold == 0] += 9
    updated, _ = adjust(altered, x, group, people)
    np.testing.assert_allclose(updated[fold == 0] - a[fold == 0], 9, atol=1e-12)


def test_coso_season_cells_and_two_reader_passes_keep_the_original_order(monkeypatch):
    import w39_week42_seasons as seasonal

    kinds = np.array(["cookie", "future", "past", "yesterday", "past", "yesterday"])
    times = np.array(["t2", "t1", "t2", "t2", "t1", "t3"])
    groups = seasonal.season_groups(kinds, times)
    assert [x.nonzero()[0].tolist() for x in groups["yesterdayAndFuture"]] == [[3], [1]]
    assert [x.nonzero()[0].tolist() for x in groups["distantPast"]] == [[2], [4]]
    rows = [{"id": str(i), "kind": k, "text": "one two"} for i, k in enumerate(kinds)]
    panels = {}
    for i, k in enumerate(kinds):
        v = [3] * 8
        v[FEATURES.index("pleasantness")] = 1 + i % 5
        panels.setdefault("G56" if k == "cookie" else "G50", {})[str(i)] = v
    monkeypatch.setattr(seasonal, "answer_panel", lambda w, j, n: (panels[j], {}))
    p, _ = seasonal.seasonal_plain(None, rows)
    np.testing.assert_allclose(p[:, 1], [-2, -1, 0, 1, 2, -2])
    panels["G50"] = dict(reversed(panels["G50"].items()))
    with pytest.raises(ValueError, match="original roster"):
        seasonal.seasonal_plain(None, rows)


def test_event_shuffle_preserves_feeling_rating_pairs_and_has_no_self_donors():
    from w39_week42_event_shuffles import donors

    feelings = np.array(["a", "b", "a", "c", "b", "c", "b", "a", "a", "b"])
    original = np.arange(len(feelings))
    for draw in (0, 19, 199):
        donor = donors(feelings, draw)
        np.testing.assert_array_equal(feelings[donor], feelings)
        np.testing.assert_array_equal(np.sort(donor), original)
        np.testing.assert_array_equal(donors(feelings, draw), donor)
        assert (donor != original).all()
    with pytest.raises(ValueError, match="no other text"):
        donors(np.array(["a", "b", "b"]), 0)


def test_event_shuffle_requires_both_parent_interval_comparisons_and_above_verdict():
    from types import SimpleNamespace

    from w39_week42_event_shuffles import parent_rules

    pairs = [{"j": i, "q": i, "own_lo": 0.7, "own_hi": 0.8} for i in range(len(FEATURES))]
    for field in ("suddenness", "social_norms"):
        pairs[FEATURES.index(field)].update(own_lo=0.1, own_hi=0.3)
    op = SimpleNamespace(verdict=lambda *args: {"verdict": "met"})
    assert parent_rules(op, {"pairs": pairs})["both"]
    pairs[FEATURES.index("pleasantness")]["own_lo"] = 0.3
    assert parent_rules(op, {"pairs": pairs}) == {
        "pleasantness": False, "self_responsblt": True, "both": False
    }
    op.verdict = lambda *args: {"verdict": "undecided"}
    assert not any(parent_rules(op, {"pairs": pairs}).values())


def test_q83_selects_smallest_prefixed_sentence_digests_independent_of_input_order():
    import hashlib

    from w39_week42_rosters import sentence_sample

    rows = [{"id": str(i)} for i in range(15)]
    reference = sorted(
        (hashlib.sha256(f"R42:agree:sentences:{i}".encode()).digest(), str(i))
        for i in range(15)
    )
    assert [r["id"] for r in sentence_sample(rows[::-1], 4)] == [i for _, i in reference[:4]]
    with pytest.raises(ValueError, match="Repeated sentence"):
        sentence_sample(rows + rows[:1], 4)


def test_named_loss_adjustment_uses_only_anxious_texts_with_known_marks_and_need():
    from w39_week42_named_loss import adjusted_contrast

    rng = np.random.default_rng(273)
    people = np.repeat(np.arange(80), 2)
    marks = np.tile([0, 1], 80)
    need = np.zeros(len(marks), int)
    anxious = np.ones(len(marks), bool)
    need[1], marks[3], anxious[5] = -1, -1, False
    eligible = np.ones(len(marks), bool)
    eligible[[1, 3, 5]] = False
    x = rng.normal(size=(len(marks), 2))
    y = 2.1 + 0.8 * (marks == 1) + x @ [1.4, -2.5]
    y[~eligible] = 10000
    left, right, adjusted = adjusted_contrast(y, x, people, need, anxious, marks, "test")
    np.testing.assert_array_equal(left | right, eligible)
    assert not np.any(left & right)
    assert np.isnan(adjusted[~eligible]).all()
    np.testing.assert_allclose(adjusted[eligible], 2.1 + 0.8 * left[eligible], atol=1e-12)
