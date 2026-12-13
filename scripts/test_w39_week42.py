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


def test_second_reader_requires_whole_matching_source_across_checkpoints(tmp_path, monkeypatch):
    import w39_week42_second as second

    monkeypatch.setitem(second.JOBS, "coso", ("G50", 3))
    monkeypatch.setitem(second.Q82_START, "coso", 1)
    keys = [hashlib.sha256(bytes([i])).hexdigest() for i in range(5)]

    def save(start, stop):
        folder = tmp_path / "week42/inputs/appraisals/Q82" / f"{start}-{stop}"
        folder.mkdir(parents=True)
        for i in range(start, stop):
            lane.append(folder / "codes.jsonl", {
                "id": keys[i], **dict.fromkeys(FEATURES, None if i == 2 else i + 1),
            })
        dest = folder / "manifest.json"
        lane.write(dest, {
            "job": "Q82", "start": start, "stop": stop, "fields": list(FEATURES),
            "orderPin": hash_ids(keys[start:stop]), "sourceOrderPin": second.Q82_ORDER,
            "protocolPin": second.Q82_PROTOCOL, "codesPin": lane.pin(folder / "codes.jsonl"),
        })
        return dest

    save(0, 3)
    with pytest.raises(ValueError, match="not completed"):
        second.second_answers(tmp_path, "coso", keys[1:4])
    last = save(3, 5)
    values, pins = second.second_answers(tmp_path, "coso", keys[1:4])
    assert list(pins) == ["0-3", "3-5"]
    np.testing.assert_array_equal(values[:, 0], [2, np.nan, 4])
    with pytest.raises(ValueError, match="different texts or orders"):
        second.second_answers(tmp_path, "coso", keys[3:0:-1])
    lane.write(last, {**lane.read(last), "protocolPin": "different"})
    with pytest.raises(ValueError, match="mixed"):
        second.second_answers(tmp_path, "coso", keys[1:4])


def test_paired_controls_use_common_ratings_and_full_pass_reliability():
    from w39_week42_second import paired_controls

    groups = np.arange(130)
    first = np.full((len(groups), 8), 3.)
    first[:, FEATURES.index("pleasantness")] = 1 + groups % 5
    second = first.copy()
    first[0] = np.nan
    second[::7, FEATURES.index("unpleasantness")] = 1
    scores, stats, precision = paired_controls(first, second, groups)
    assert stats["writers"] == 129
    assert np.isnan(scores["mean"][0]) and np.isfinite(scores["B"][0])
    for key, estimates in precision.items():
        assert 0 < estimates["B"] == stats[key] < 1
        assert estimates["mean"] == pytest.approx(2 * stats[key] / (1 + stats[key]))
    _, _, constant = paired_controls(first, np.full_like(second, 3), groups)
    assert all(v == {"B": None, "mean": None} for v in constant.values())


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


def test_event_shuffle_extension_matches_uninterrupted_registered_operator(tmp_path):
    from importlib.util import module_from_spec, spec_from_file_location
    from pathlib import Path
    from zipfile import ZipFile

    from w39_week42_event_repeat import adds_draws

    with ZipFile(Path(__file__).resolve().parents[1] / "docs/exchange/PREFLIGHT_2026-12-09.zip") as source:
        path = tmp_path / "op_lead.py"
        path.write_bytes(source.read("PREFLIGHT_2026-12-09/ops/op_lead.py"))
    spec = spec_from_file_location("fixture_op_lead", path)
    op = module_from_spec(spec)
    spec.loader.exec_module(op)
    rng = np.random.default_rng(403)
    people = np.repeat(np.arange(70), 1 + np.arange(70) % 3)
    x = rng.normal(size=(len(people), 2))
    a = rng.normal(size=len(people))
    # Plant the signal on precisely the first donor assignment of the new batch.
    members = [np.flatnonzero(people == i) for i in range(70)]
    donor_rng = np.random.default_rng([0, 4])
    for _ in range(8):
        donors = donor_rng.permutation(70)
    perm = np.concatenate([members[j][np.arange(len(members[i])) % len(members[j])]
                           for i, j in enumerate(donors)])
    y = a[perm] + x[:, 0] * .3 + rng.normal(scale=.05, size=len(people))
    args = {"group": people, "B": 16, "rel_b": [1, .76]}
    first = op.run(y, a, x, n_shuffle=7, **args)
    whole = op.run(y, a, x, n_shuffle=30, **args)
    def check():
        pass

    tail = list(adds_draws(op, y, a, x, people, skip=7, count=23, bootstrap=16, check=check))
    assert sum(tail) == whole["shuffles"]["adds"] - first["shuffles"]["adds"]
    assert tail[0]
    assert 0 < sum(tail) < len(tail)
    assert list(adds_draws(op, y, a, x, people, skip=24, count=6, bootstrap=16, check=check)) == tail[-6:]


def test_wave_adjustment_uses_other_writers_and_centers_paired_waves():
    from w39_week42_wave_pairs import centered_by_writer, crossfit_wave_adjustment

    scores = np.array([[1., 5., 7.], [2., np.nan, np.nan], [4., 8., 2.]])
    mask = np.array([[True, True, False], [True, False, False], [True, False, True]])
    np.testing.assert_allclose(centered_by_writer(scores, mask),
                               [[-2, 2, np.nan], [np.nan]*3, [1, np.nan, -1]], equal_nan=True)
    values = np.arange(45, dtype=float) % 9
    wave = np.tile(np.arange(3), 15)
    folds = np.repeat(np.arange(15) % 5, 3)
    base = crossfit_wave_adjustment(values, wave, folds)
    changed = values.copy()
    changed[0] = 1000
    same_fold_other_rows = (folds == folds[0]) & (np.arange(len(folds)) != 0)
    np.testing.assert_array_equal(crossfit_wave_adjustment(changed, wave, folds)[same_fold_other_rows],
                                  base[same_fold_other_rows])
    for i in range(len(values)):
        train = values[folds != folds[i]]
        def midrank(x, train=train):
            return (sum(train < x) + .5 * sum(train == x) + .5) / len(train)
        other = values[(folds != folds[i]) & (wave == wave[i])]
        assert np.isclose(base[i], midrank(values[i]) - np.mean([midrank(x) for x in other]))


def test_event_forecast_half_identity(tmp_path):
    import hashlib

    import numpy as np
    import pytest
    from w39_week42_blocks import event_writer_halves, writer_halves

    source = tmp_path / "copies/events.npz"
    source.parent.mkdir()
    np.savez(source, id=["c", "b", "a"], writer=["second", "first", "first"])
    pin = hashlib.sha256(source.read_bytes()).hexdigest()
    mapped = event_writer_halves(tmp_path, pin, [0, 1, 1], ["c", "a", "b"], 2)
    assert np.array_equal(mapped, writer_halves(["second", "first"]))
    with pytest.raises(ValueError, match="multiple opaque"):
        event_writer_halves(tmp_path, pin, [0, 0, 1], ["a", "c", "b"], 2)


def test_concern_shuffle_preserves_whole_vectors():
    import numpy as np
    from w39_week42_event_shuffles import donors

    group = np.zeros(30, dtype=int)
    order = donors(group, 3, unit="TP164-TP94g")
    assert np.array_equal(np.sort(order), np.arange(len(group)))
    assert np.all(order != np.arange(len(group)))
    assert np.array_equal(order, donors(group, 3, unit="TP164-TP94g"))
    assert not np.array_equal(order, donors(group, 4, unit="TP164-TP94g"))


def test_talk_halves_bind_opaque_speaker_order_to_the_twenty_message_sample():
    from w39_week42_blocks import writer_halves
    from w39_week42_event_forecast_halves import talk_halves

    first = [{"writer": speaker} for speaker in ["z", "a"] for _ in range(20)]
    rest = [{"writer": "a"}, {"writer": "z"}, {"writer": "a"}]
    halves, groups = talk_halves(first, rest, 2)
    np.testing.assert_array_equal(halves, writer_halves(["a", "z"]))
    np.testing.assert_array_equal(groups, [1] * 20 + [0] * 20 + [0, 1, 0])
    with pytest.raises(ValueError, match="speaker roster"):
        talk_halves(first[1:], rest, 2)


def test_joint_rotation_preserves_the_tag_residual_and_its_band_endpoints():
    from rapid_nulls import heads
    from w39_anxiety_loss import outside_tags
    from w39_week42_loss_bands import band_row

    rng = np.random.default_rng(162)
    tag, sadness = rng.normal(size=(3, 12)), rng.normal(size=(1, 12))
    original = outside_tags(sadness, tag)
    rotated = heads(np.vstack([sadness, tag]), "TP102", "rot", 3)
    np.testing.assert_allclose(outside_tags(rotated[:1], rotated[1:]),
                               heads(original, "TP102", "rot", 3), atol=1e-12)
    assert band_row(.25, -.15, .25)["position"] == "inside"
    assert band_row(.26, -.15, .25)["position"] == "above"


def test_talk_coverage_weights_speakers_and_bounds_every_missing_answer():
    from w39_week42_talk_coverage import compare

    # Two possible extremes are attained by reversing the missing answers across roles.
    groups = {"other": [(8, 8, 0), (2, 0, 0)], "administrator": [(2, 1, 2), (3, 3, 6)]}
    result = compare(groups, lambda: None)
    other = result["groups"]["other"]
    assert other["fullyUnscoredSpeakers"] == 1
    assert other["equalSpeakerMissing"] == .5 and other["messageMissing"] == .2
    assert result["missingDifference"] == -.25
    assert result["availableMeanDifference"] == 2
    assert result["fullDifferenceBounds"] == [-1.5, 4.5]
    assert result["zeroInBounds"] and result["bootstrapDraws"] == 2000
    complete = compare({"other": [(2, 2, -4)], "administrator": [(4, 4, 8)]}, lambda: None)
    assert complete["missingInterval"] == [0, 0]
    assert complete["fullDifferenceBounds"] == [4, 4] and not complete["zeroInBounds"]


def test_talk_missing_scenarios_keep_complete_and_partial_scores_separate():
    from w39_week42_talk_sensitivity import scenarios

    controls = np.array([[1, 2], [3, np.nan], [5, -2]])
    sizes, usable = np.array([2, 3, 4]), np.array([2, 0, 3])
    runs = {name: (keep, x) for name, keep, x in scenarios(controls, sizes, usable)}
    np.testing.assert_array_equal(runs["scored-speakers"][0], [True, False, True])
    np.testing.assert_array_equal(runs["coverage-feature"][1][:, 2], [0, 1, .25])
    for name, expected in (("low", [2, -4, -2.5]), ("neutral", [2, 0, -1.5]), ("high", [2, 4, -.5])):
        assert runs[name][0].all()
        np.testing.assert_array_equal(runs[name][1][:, 0], controls[:, 0])
        np.testing.assert_array_equal(runs[name][1][:, 1], expected)
    with pytest.raises(ValueError, match="coverage"):
        list(scenarios(controls, sizes, sizes))
