"""Constructed checks for the December 12 protocols. No participant record is read."""

import json
from pathlib import Path

import numpy as np
import pytest
import word_table_lane as lane
from w39_event import RATINGS
from w39_rate import protocol
from w39_week42 import JOBS
from w39_week42_topup import PACKET, READER_JOBS
from w39_week42_topup_gpu import LABEL_PROMPT, deliver_revisions, inputs, sides
from w39_week42_topup_pairs import columns
from w39_week42_topup_shapes import coefficients


def test_topup_label_words_and_dispatch():
    assert READER_JOBS <= JOBS.keys()
    packet = (Path(__file__).resolve().parents[1] / PACKET).read_text("utf8")
    assert "> " + LABEL_PROMPT + "\n" in packet
    text, schema, parse = protocol("r43_outcome")
    assert text.count("[wording]") == 1 and schema is None
    for kind in ("NET", "SINGLE", "OTHERS"):
        for t in ("FORWARD", "NOT"):
            assert parse(kind + " " + t) == {"kind": kind, "time": t}
    for value in ("NET", "others not", "NET NOT because", "SINGLE / FORWARD"):
        assert parse(value) is None
    _, fmt, check = protocol("r43_asks_back")
    assert fmt["required"] == ["asks_back"] and check({"asks_back": "yes"}) == {"asks_back": "yes"}


def test_revision_return_keeps_both_sides_missing_and_private(tmp_path):
    items = [{"id": "opaque", "old": "", "new": "example text"}]
    path = tmp_path / "reader.jsonl"
    lane.append(path, items[0])
    assert inputs(path, lane.pin(path), 1, ("old", "new")) == items
    job = tmp_path / "rows.jsonl"
    for i, item in enumerate(sides(items, ("old", "new"))):
        lane.append(job, dict(item, index=i, binding="test-protocol", values=[4] * 8 if i else None))
    with pytest.raises(ValueError, match="counts"):
        deliver_revisions(tmp_path, items, job, lane.pin(job), "test-protocol", 2)
    assert not (tmp_path / "G62-manifest.json").exists()
    receipt = deliver_revisions(tmp_path, items, job, lane.pin(job), "test-protocol", 1)
    assert receipt["valid"] == 1 and receipt["rows"] == 2
    output = [json.loads(row) for row in (tmp_path / receipt["file"]).read_bytes().splitlines()]
    assert output == [
        {"id": "opaque", "side": s, **dict.fromkeys(lane.core.FEATURES, n)}
        for s, n in (("old", None), ("new", 4))
    ]
    assert deliver_revisions(tmp_path, items, job, lane.pin(job), "test-protocol", 1) == receipt
    with pytest.raises(ValueError):
        inputs(path, lane.pin(path), 1, ("old", "new", "target"))


def test_revision_receiver_checks_native_worker_separately_from_venv_launcher(tmp_path, monkeypatch):
    import w39_week42_topup_gpu as reader
    import word_table_g3_follow

    week = tmp_path / "week"
    job = week / "jobs/G62"
    arm = job / "W-features"
    arm.mkdir(parents=True)
    exchange = tmp_path / "bench/T92-G62"
    exchange.mkdir(parents=True)
    rows = [{"id": f"{i:064x}", "old": "", "new": ""} for i in range(616)]
    source = exchange / "reader.jsonl"
    source.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf8")
    monkeypatch.setattr(reader, "REVISION_PIN", lane.pin(source))
    items = sides(rows, ("old", "new"))
    lane.write(arm / "protocol.json", {"schema": {"required": list(lane.core.FEATURES)},
                                       "inputPin": reader.hash_ids(r["id"] for r in items)})
    protocol_pin = lane.pin(arm / "protocol.json")
    scores = arm / "rows.jsonl"
    scores.write_text("".join(json.dumps({"index": i, "id": r["id"], "binding": protocol_pin, "values": None})
                              + "\n" for i, r in enumerate(items)), encoding="utf8")
    panel = {"rows": len(items), "valid": 0, "rowsPin": lane.pin(scores), "protocolPin": protocol_pin}
    owner = {"job": "G62", "pid": 102, "createdTicks": 2000}
    lane.write(job / "owner.json", owner)
    lane.write(arm / "done.json", panel)
    lane.write(job / "done.json", {"arm": panel, "sourcePin": reader.REVISION_PIN, "owner": owner})
    dispatch = week / "week42/blocks/01/workstation_gpu"
    dispatch.mkdir(parents=True)
    lane.write(dispatch / "status.json", {"units": {"G62": {"state": "done", "exit": 0,
                                                              "nativeExited": True, "pid": 101}}})
    monkeypatch.setattr(word_table_g3_follow, "native_alive", lambda actual: actual == owner)
    with pytest.raises(ValueError, match="owner"):
        reader.return_revisions(week, 1)
    assert not (exchange / "G62-manifest.json").exists()
    monkeypatch.setattr(word_table_g3_follow, "native_alive", lambda actual: False)
    assert reader.return_revisions(week, 1)["rows"] == 1232


def test_event_composites_standardize_before_taking_the_maximum():
    rng = np.random.default_rng(33)
    y = rng.normal(size=(30, len(RATINGS))) * np.arange(1, len(RATINGS) + 1)
    y[0, RATINGS.index("self_control")] = np.nan
    z = columns(y)
    assert z.shape == (30, 24)
    assert np.isnan(z[0, -2])
    std = (y - np.nanmean(y, axis=0)) / np.nanstd(y, axis=0)
    known = dict(zip(RATINGS, std.T, strict=True))
    assert np.allclose(z[:, -1], known["other_responsblt"] - known["self_responsblt"])
    assert np.allclose(z[1:, -2], (np.maximum(known["self_control"], known["other_control"])
                       - known["chance_control"] - known["accept_conseq"] + known["effort"])[1:])


def test_source_calibration_preserves_the_sign_of_the_measured_coefficient():
    rng = np.random.default_rng(34)
    x = rng.normal(size=(100, 2))
    y = (-0.25 * x[:, 0] + 0.4 * x[:, 1] + rng.normal(size=100))[:, None]
    measured, settings = coefficients(y, x, ["score"], 0.8)
    assert measured["score"]["length"] < 0 and settings["PF_BL"] < 0
    assert settings["PF_N"] == 100


def test_audit_preserves_source_order_mixed_colours_and_reviewed_controls(tmp_path, monkeypatch):
    import csv

    import w39_week42_topup_audit as audit

    intake = tmp_path / "week42/intake"
    intake.mkdir(parents=True)
    table = intake / audit.TABLE
    rows = []
    with table.open("w", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["repository", "study", "colour"])
        writer.writerow(["another repository", "unrelated", "green"])
        writer.writerow(["tompathy (engine)", "unrelated", "evergreen"])
        for number, (key, (form, metric)) in enumerate(audit.QUANTITIES.items(), 3):
            writer.writerow(["tompathy (engine)", key, "red and green"])
            rows.append({"study": key, "sourceRecord": number, "sourceColour": "red and green",
                         "date": "2026-12-12", "form": form, "registeredQuantity": metric,
                         "blogOpenings": key in audit.BLOG, "disposition": "example"})
    monkeypatch.setattr(audit, "TABLE_PIN", lane.pin(table))
    review = intake / audit.REGISTRY
    lane.write(review, {"sourcePin": audit.TABLE_PIN, "rows": rows})
    monkeypatch.setattr(audit, "REGISTRY_PIN", lane.pin(review))
    result = audit.classify(tmp_path)
    assert (result["total"], result["round42"], result["blogRows"], result["auditVerdicts"]) == (50, 9, 6, 0)
    assert result["rows"][0]["sourceRecord"] == 3
    rows[0]["disposition"] = "use filed controls"
    lane.write(review, {"sourcePin": audit.TABLE_PIN, "rows": rows})
    with pytest.raises(ValueError, match="TP181-sources"):
        audit.classify(tmp_path)


def test_reread_distinguishes_margin_void_and_missing_calibration(tmp_path):
    import importlib.util
    from zipfile import ZipFile

    from w39_week42_topup import BUNDLE, BUNDLE_PIN, PACKET_PIN
    from w39_week42_topup_reread import calibration, display_count, parents, read_add

    bundle = Path(__file__).resolve().parents[1] / "docs/exchange" / BUNDLE
    with ZipFile(bundle) as archive:
        source = tmp_path / "op_lead.py"
        source.write_bytes(archive.read("PREFLIGHT_2026-12-12/ops/op_lead.py"))
    spec = importlib.util.spec_from_file_location("test_topup_lead", source)
    op = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(op)
    result = {"scores": {"rating": {"n": 100}}, "shuffles": {"adds": 0, "n": 200},
              "mean": {"adds": {"est": 0.04, "lo": 0.01, "hi": 0.06}}}
    assert read_add(op, result, "mean", {"margin": .04})["call"] == "adds"
    assert read_add(op, result, "mean", {"margin": .05})["call"] == "could not say"
    assert read_add(op, result, "mean", {"margin": None})["call"] == "unavailable"
    result["shuffles"]["adds"] = 21
    void = read_add(op, result, "mean", {"margin": .01})
    assert void["call"] == "void" and "21 of 200" in void["operatorReason"]
    empty = {"void": True, "mean": None, "scores": {}, "reason": "too few writers"}
    for target in ("mean", "rating"):
        assert read_add(op, empty, target, {"margin": .01})["call"] == "void"
    assert display_count(["adds"] * 2 + ["unavailable"] + ["could not say"] * 5)["rule"].startswith("unresolved")
    assert display_count(["adds"] * 3 + ["void"] * 5)["rule"].startswith("three or more")
    assert display_count(["void"] + ["could not say"] * 7)["rule"].startswith("fewer than three")
    assert "TP160-talk" in parents(True) and "TP160-talk-early" not in parents(True)
    assert "TP160-talk-early" in parents(False) and "TP160-talk" not in parents(False)
    bound = {"state": "complete", "bundlePin": BUNDLE_PIN, "packetPin": PACKET_PIN,
             "notes": ["# m_adds\t0.035000\tset by cell\tNOTHING",
                       "# smallest planted add recovered\tnone in this table"],
             "table": [{"bx": "0", "adds_p95": "0.035000"}, {"bx": "0.3", "adds_p95": "0.2"}]}
    assert calibration(bound) == {"margin": .035, "nullCell": "NOTHING", "smallestRecovered": None}
    bound["table"][0]["adds_p95"] = "0.08"
    with pytest.raises(ValueError, match="margin"):
        calibration(bound)


def test_spark_tag_binding_works_without_a_dataframe_library(tmp_path, monkeypatch):
    import importlib
    import sys

    import w39_week42_topup_bindings as bindings

    monkeypatch.setitem(sys.modules, "pandas", None)
    importlib.reload(bindings)
    parent = tmp_path / "jobs/Q37/real-world-worry-waves"
    parent.mkdir(parents=True)
    lane.write(parent / "done.json", {"rows": 4})
    bound = bindings.measure(tmp_path, "TP180-bind", lambda: None)
    assert bound["absent"] == ["compassion"] and bound["rows"] == 4


def test_calibration_counts_scored_writers_when_a_plain_rating_is_missing(tmp_path):
    from w39_week42_topup_shapes import correct_census

    x = np.random.default_rng(14).normal(size=(20, 2))
    score = x[:, :1].copy() + x[:, 1:] * .2
    x[0, 1] = np.nan
    rows, settings = coefficients(score, x, ["Openness"], .9)
    assert (settings["PF_N"], rows["Openness"]["plainFitWriters"]) == (20, 19)
    parent = tmp_path / "cards/TP160-stories/result.json"
    parent.parent.mkdir(parents=True)
    lane.write(parent, {"primary": "both", "scoreNames": ["Openness"], "counts": [20],
                        "plainObserved": [20, 19], "panels": {"both": {"results": {"registered": {
                            "scores": {"Openness": {"n": 20}}}}}}})
    first = tmp_path / "cards/TP173-bind-stories/result.json"
    first.parent.mkdir()
    lane.write(first, {"source": "stories", "unit": "TP173-bind-stories", "parent": "TP160-stories",
                       "sourceReceiptPin": lane.pin(parent), "scriptAcceptsWeights": True,
                       "settings": {**settings, "PF_N": 19}, "coefficients": {
                           "Openness": {"writers": 19, "length": .2, "pleasantness": .3}}})
    repaired = correct_census(tmp_path, "stories")
    assert repaired["settings"] == settings
    assert repaired["coefficients"]["Openness"] == {
        "writers": 20, "plainFitWriters": 19, "length": .2, "pleasantness": .3}
    assert repaired["firstBindingPin"] == lane.pin(first)

    # The other host can use the exact archived receipts without copying any rows.
    week = tmp_path / ".local/week"
    bind_copy = week / "week42/verified/33/TP173-bind-stories.json"
    parent_copy = week / "week42/verified/06/TP160-stories.json"
    public = tmp_path / "docs/exchange/r42/block-33/results/TP173-bind-stories.json"
    for copy, original in ((bind_copy, first), (parent_copy, parent)):
        copy.parent.mkdir(parents=True)
        copy.write_bytes(original.read_bytes())
    public.parent.mkdir(parents=True)
    lane.write(public, {"sourceReceiptPin": lane.pin(first)})
    assert correct_census(week, "stories") == repaired
    bind_copy.write_bytes(bind_copy.read_bytes() + b" ")
    with pytest.raises(ValueError, match="Registered file differs"):
        correct_census(week, "stories")


def test_event_calibration_decides_from_all_null_cells_and_the_planted_arm():
    import csv
    from io import StringIO
    from zipfile import ZipFile

    from w39_week42_topup import BUNDLE
    from w39_week42_topup_cal import event_gate

    with ZipFile(Path(__file__).resolve().parents[1] / "docs/exchange" / BUNDLE) as archive:
        lines = archive.read("PREFLIGHT_2026-12-12/pf_events.txt").decode().splitlines()
    rows = list(csv.DictReader(StringIO("\n".join(row for row in lines if row and not row.startswith("#"))),
                               delimiter="\t"))
    gate = event_gate(rows)
    assert gate["passed"] and (gate["maxNullMet"], gate["smallestPlantedFound"]) == (1, .05)
    rows[0]["met"] = "0.1000"
    assert not event_gate(rows)["passed"]
    rows[0]["met"] = "0"
    for row in rows:
        if row["world"] == "NEED":
            row["met"] = "0.75"
    assert event_gate(rows)["smallestPlantedFound"] is None and not event_gate(rows)["passed"]
    with pytest.raises(ValueError, match="Incomplete"):
        event_gate(rows[1:])


def test_isear_targets_preserve_steps_and_missing_causes(tmp_path):
    from w39_week42_topup_bindings import isear_rows
    from w39_week42_topup_isear import targets

    meta = tmp_path / "meta.json"
    lane.write(meta, [["r", "p", "unused-a", "unused-b", "joy", "1", "0", "4", "0"]])
    rows = isear_rows(meta)
    assert rows == [("r", "p", "joy", "1", "0", "4", "0")]
    codes = [rows[0][3:], [2, 3, 1, 1], [3, 2, 2, 2], [0, 1, 3, 3], [1, 2, 4, 4]]
    assert np.allclose(targets(codes), [
        [1, np.nan, 4, np.nan, np.nan], [2, 3, 1, 1, 0], [3, 2, 2, 0, 1],
        [np.nan, 1, 3, 0, 1], [1, 2, 4, 0, 0]], equal_nan=True)
    with pytest.raises(ValueError, match="response code"):
        targets([[4, 0, 0, 0]])


def test_isear_supplement_reuses_the_exact_historical_batch(tmp_path):
    from scipy.special import expit
    from w39_week42_topup_isear import checked_vectors

    path = tmp_path / "0000000.npz"
    rows = [{"id": "one", "text": "One."}, {"id": "two", "text": "Two."}]
    x = np.eye(2)
    bias = np.array([.1, .2])
    historical = expit(x + bias)
    args = (path, rows, historical, x, bias, "bound")
    got, gap = checked_vectors(*args, lambda texts: x)
    assert gap == 0 and np.array_equal(got, x)
    def no_encoder(texts):
        pytest.fail("A completed vector batch was encoded again")
    assert np.array_equal(checked_vectors(*args, no_encoder)[0], got)
    with pytest.raises(ValueError, match="different inputs"):
        checked_vectors(path, list(reversed(rows)), historical, x, bias, "bound", no_encoder)
    with pytest.raises(ValueError, match="different inputs"):
        checked_vectors(*args[:-1], "other-registration", no_encoder)
    with pytest.raises(ValueError, match="does not reproduce"):
        checked_vectors(path, rows, historical + .02, x, bias, "bound", no_encoder)


def test_green_feature_audit_aligns_each_original_writer_and_held_out_forecast():
    import hashlib
    import hmac

    from w39_week42_topup_audit_features import align

    secret = b"synthetic audit"
    ids = [17, 23]
    corpus = [lane.string_pin(f"R37:23:envent:{key}") for key in reversed(ids)]
    people = np.array([hmac.new(secret, name, hashlib.sha256).hexdigest() for name in (b"B", b"A")])
    assert align(ids, ["A", "B"], corpus, people, secret) == [1, 0]
    with pytest.raises(ValueError, match="forecast order"):
        align(ids, ["B", "A"], corpus, people, secret)
    with pytest.raises(ValueError, match="Duplicate"):
        align(ids * 2, ["A", "B"] * 2, corpus, people, secret)


def test_isear_registered_calls_keep_both_rows_of_each_respondent(tmp_path, monkeypatch):
    import w39_week42_topup_isear as study

    op = tmp_path / "bundle43/ops/op_blocks.py"
    op.parent.mkdir(parents=True)
    op.write_text(
        "def run(y,blocks,group,base,steps,rot,**kw):\n"
        "    assert base == ['feeling'] and steps[0] == ('need_after_all',['channel'],['need'])\n"
        "    assert kw == dict(n_folds=5,ridge=1.,B=2000,n_shuffle=200,seed=0,score_names="
        "['PLEA','EXPC','INTS','CAUS-self','CAUS-another'])\n"
        "    assert rot['need'].shape == (200, *blocks['need'].shape)\n"
        "    return dict(people=sorted(set(group.tolist())), rows=len(y), steps=len(steps))\n"
        "def verdict(result,kind,m,step,group):\n"
        "    assert (kind,m,step,group) == ('adds',.01,'need_after_all','all')\n"
        "    return {'verdict':'undecided'}\n", encoding="utf8")
    cards = tmp_path / "cards"
    for name in (*study.UNITS, "TP175-bind", "TP175-cal", "TP182-qualify-workstation"):
        (cards / name).mkdir(parents=True)
    bound, qual = cards / "TP175-bind/result.json", cards / "TP182-qualify-workstation/result.json"
    lane.write(bound, {})
    lane.write(qual, {"selftests": {"operators": {"blocks": {"sha256": lane.pin(op), "passed": True}}}})
    table = cards / "TP175-cal/pf_events.tsv"
    table.write_text("constructed", encoding="utf8")
    lane.write(table.parent / "result.json", {"bundlePin": study.BUNDLE_PIN, "state": "complete", "table": [],
               "tablePin": lane.pin(table), "pins": {"binding": lane.pin(bound), "qualification": lane.pin(qual)}})
    rng = np.random.default_rng(42)
    keys = [f"person-{i}" for i in range(20)]
    who = np.repeat(np.arange(20), 2)
    x = rng.normal(size=(40, 2))
    arrays = (rng.normal(size=(40, 5)), {"feeling": np.tile(np.eye(2), (20, 1)), "need": x, "channel": x},
              keys, who, x, np.eye(2), np.zeros(2), {"batch": "pin"}, 0.)
    monkeypatch.setattr(study, "inputs", lambda *args: arrays)
    monkeypatch.setattr(study, "event_gate", lambda rows: {"passed": False})
    with pytest.raises(ValueError, match="gate did not pass"):
        study.fit(tmp_path, "TP175-event", lambda: None)
    monkeypatch.setattr(study, "event_gate", lambda rows: {"passed": True})
    primary = study.fit(tmp_path, "TP175-event", lambda: None)
    assert primary["fits"]["all"]["rows"] == 40
    lane.write(cards / "TP175-event/result.json", primary)
    halves = study.fit(tmp_path, "TP175-halves", lambda: None)["fits"]
    assert all((half["people"], half["rows"]) == (10, 20) for half in halves.values())
    assert set(halves["0"]["result"]["people"]).isdisjoint(halves["1"]["result"]["people"])
    description = study.fit(tmp_path, "TP175-respondent", lambda: None)
    assert description["role"] == "descriptive" and description["fits"]["all"]["rows"] == 20


def test_writer_calibration_reuses_completed_table_and_reconstructs_rater_agreement(tmp_path, monkeypatch):
    from math import sqrt

    import w39_week42_topup_writer_cal as cal

    for variance in (0, .25, 1, 4):
        observed_split = 1 / sqrt((1 + variance / 2) * (1 + variance / 3))
        assert cal.rater_noise(observed_split) == pytest.approx(variance)
    with pytest.raises(ValueError):
        cal.rater_noise(0)

    def simulate(cmd, check, env):
        Path(env["PF_OUT"]).write_text("n\tN_REP\n" + "1200\t20\n" * 12, encoding="utf8")
        assert env["PF_PROCS"] == "1" and env["PF_SHAPES"] == "1200"
        return 0

    settings = {"PF_SHAPES": 1200, "PF_REL": .93}
    monkeypatch.setattr(cal, "guarded_child", simulate)
    first = cal.source_table(tmp_path, tmp_path, "lead", settings, {"binding": "test"}, lambda: None)
    monkeypatch.setattr(cal, "guarded_child", lambda *args, **kw: pytest.fail("completed table repeated"))
    assert cal.source_table(tmp_path, tmp_path, "lead", settings, {"binding": "test"}, lambda: None) == first
    with pytest.raises(ValueError, match="different source"):
        cal.source_table(tmp_path, tmp_path, "lead", settings, {"binding": "changed"}, lambda: None)


def test_blind_outcome_list_binds_the_two_source_rosters_routes_and_landing(tmp_path, monkeypatch):
    import w39_week42_topup_labels as labels
    from w39_week42_topup import BUNDLE_PIN, PACKET_PIN

    questions = {("source", str(i)): f"Question {i}?" for i in range(60)}
    rows = labels.blind_rows(questions)
    outcomes = [{"source": s, "outcome": k, "id": labels.question_id(s, k),
                 "tp160": [s] if i < 58 else [], "tp163": []} for i, (s, k) in enumerate(questions)]
    forms = {f"group{j}": {"routes": {}} for j in range(11)}
    for i in range(38):
        item, unit, forecast = outcomes[59 - i], f"group{i % 11}", str(i)
        item["tp163"].append({"unit": unit, "forecast": forecast})
        forms[unit]["routes"][forecast] = item["id"]
    other = {str(i): {"classification": v} for i, v in enumerate(["form B"]*5 + ["form C"]*5 + ["qualification"]*2)}
    coverage = {"outcomes": outcomes, "sourceCounts": {"source": 60}, "formA": forms, "otherUnits": other}
    blind, info = labels.seal(list(reversed(rows)), coverage)
    assert blind == labels.encode_rows(rows) and info["rows"] == 60 and info["additionalTP163Outcomes"] == 2
    with pytest.raises(ValueError, match="duplicate"):
        labels.seal(rows + [rows[0]], coverage)
    with pytest.raises(ValueError, match="coverage"):
        labels.seal(rows[:-1], coverage)
    with pytest.raises(ValueError, match="Invalid"):
        labels.seal([dict(rows[0], previousLead=.9), *rows[1:]], coverage)
    real = forms["group0"]["routes"]["0"]
    forms["group0"]["routes"]["0"] = rows[0]["id"] if rows[0]["id"] != real else rows[1]["id"]
    with pytest.raises(ValueError, match="routes"):
        labels.seal(rows, coverage)
    forms["group0"]["routes"]["0"] = real
    folder = tmp_path / labels.ROOT
    folder.mkdir(parents=True)
    lane.write(folder / "coverage.json", coverage)
    coverage_pin = lane.pin(folder / "coverage.json")
    monkeypatch.setattr(labels, "COVERAGE_PIN", coverage_pin)
    prepared = {"state": "prepared", "unit": "TP177-list", **info, "coveragePin": coverage_pin,
                "sourcePins": labels.LOCAL_FILES | labels.SPARK_FILES}
    lane.write(folder / "prepared.json", prepared)
    (folder / "blind.jsonl").write_bytes(blind)
    aggregate = dict(labels.measure(tmp_path, lambda: None), unit="TP177-list", packetPin=PACKET_PIN, bundlePin=BUNDLE_PIN)
    assert aggregate["routes"] == 38 and not (folder / "manifest.json").exists()
    source = tmp_path / "result.json"
    lane.write(source, aggregate)
    public = tmp_path / "block/results/TP177-list.json"
    public.parent.mkdir(parents=True)
    arm = public.parent.parent / "armed.json"
    lane.write(arm, {"block": 1})
    lane.write(public, {"unit": "TP177-list", "sourceReceiptPin": lane.pin(source), "armPin": lane.pin(arm),
                        "aggregate": aggregate})
    assert labels.publish_reader_manifest(folder, public, source)["state"] == "filed"
    assert labels.publish_reader_manifest(folder, public, source)["sourceReceiptPin"] == lane.pin(source)
    lane.write(source, {"changed": True})
    with pytest.raises(ValueError, match="binding"):
        labels.publish_reader_manifest(folder, public, source)


def test_event_topic_blocks_reuse_exact_writer_folds_and_cannot_rebind(tmp_path, monkeypatch):
    import sys
    from types import SimpleNamespace

    from w39_week42_topup_writer import positions, topic_reading

    writers = np.arange(40)
    fold = writers % 5
    hot = np.eye(16)[writers % 16]
    split = [{"wtr": np.flatnonzero(fold != j), "wte": np.flatnonzero(fold == j), "Mall": hot} for j in range(5)]
    def prepare(x, people, feelings, **options):
        assert options == {"k": 16, "n_folds": 5, "seed": 41}
        assert np.array_equal(people, writers)
        return {"keep": np.ones(40, bool), "uid": writers, "folds": split, "fold_w": fold,
                "reason": "", "void": False, "topics": {"size_min": 12}}
    mock = SimpleNamespace(prepare=prepare)
    monkeypatch.setitem(sys.modules, "op_topics_extra", mock)
    assert positions(["c", "b", "a"], ["a", "c"]) == [2, 0]
    with pytest.raises(ValueError):
        positions(["a", "a"], ["a"])
    args = (tmp_path, writers, hot, writers % 3)
    first = topic_reading(*args, {"eventOrder": "same"}, lambda: None)
    assert np.array_equal(first[1], fold)
    mock.prepare = lambda *a, **k: pytest.fail("Completed topic folds were fitted a second time")
    second = topic_reading(*args, {"eventOrder": "same"}, lambda: None)
    assert first[-1] == second[-1] and np.array_equal(first[0], second[0])
    with pytest.raises(ValueError, match="different source"):
        topic_reading(*args, {"eventOrder": "changed"}, lambda: None)


def test_writer_and_observers_use_same_features_and_keep_completed_ratings(tmp_path, monkeypatch):
    import sys
    from types import SimpleNamespace

    import w39_week42_topup_writer as study

    folder = tmp_path / "cards"
    def put(path, data):
        path.parent.mkdir(exist_ok=True, parents=True)
        lane.write(path, data)
        return lane.pin(path)
    def record(unit, data):
        return put(folder / unit / "result.json", data)

    topic_path = tmp_path / "topics.py"
    lead_path = tmp_path / "lead.py"
    topic_pin, lead_pin = put(topic_path, {"toy": 1}), put(lead_path, {"toy": 2})
    shared = tmp_path / "shared-topics.py"
    shared.write_text("toy operator")
    parent = record("TP141-events", {"operatorPin": topic_pin})
    record("TP160-events", {"primary": "both-16", "pins": {"parent": parent}})
    put(tmp_path / "week41/selftests/topics_extra.json", {"passed": True, "sha256": topic_pin})
    qual = record("TP182-qualify-workstation", {"toy": 3})
    controls = {kind: {"tablePin": put(folder / f"TP176-cal/pf_{kind}.tsv", kind)} for kind in ("lead","adds")}
    controls["lead"]["rows"] = [{"cell": k, "kept": 0, "N_REP": 20, "m_leads": .1, "m_corr": .15}
                                for k in ("NOTHING","SAME","CLEANER","LENGTH")]
    controls["adds"]["notes"] = ["# m_adds\t0.2"]
    cal = dict(controls, readerAgreement=.9, pins={"ops/op_lead.py": lead_pin, "qualification": qual})
    groups, tags, plain = np.arange(10), np.zeros((10, 19)), np.ones((10, 2))
    folds = groups % 5
    blocks = [np.zeros((10,16))] * 5
    def bound(*args):
        return groups, tags, tags, groups, plain, np.zeros((10,2)), np.ones((10,2)), {"input": "same"}, cal
    monkeypatch.setattr(study, "panel", bound)
    monkeypatch.setattr(study, "topic_reading", lambda *a: (blocks, folds, "", 12, "fixed-folds"))
    monkeypatch.setattr(study, "RATINGS", ["first", "second"])
    monkeypatch.setattr(study, "TOPIC_BASE_PIN", lane.pin(shared))
    monkeypatch.setitem(sys.modules, "op_topics_extra", SimpleNamespace(__file__=str(topic_path), _ot=SimpleNamespace(__file__=str(shared))))
    calls = []
    def run(y, readings, meter, **options):
        k, = options["score_names"]
        assert readings["topics"] is blocks and readings["tags"] is tags and meter is plain
        assert options["folds"] is folds and options["group"] is groups and options["rel_b"] == [1., .9]
        calls.append((k, y[0]))
        return {"scores": {k: {"median": float(y[0])}}, "counts": {"n": 10}}
    def word(v, ordinary, corrected, k):
        assert (ordinary, corrected) == (.1, .15)
        return {"word": "kept" if v["scores"][k]["median"] else "gone"}
    monkeypatch.setitem(sys.modules, "op_lead", SimpleNamespace(__file__=str(lead_path), run=run, word=word,
                        verdict=lambda *args: {"verdict":"undecided"}))
    monkeypatch.setattr("w39_week41.use_operators", lambda *args: None)
    writer, readers = folder / "TP176-writer", folder / "TP176-readers"
    writer.mkdir()
    readers.mkdir()
    own = study.fit(tmp_path, writer.name, writer, lambda: None)
    assert study.fit(tmp_path, writer.name, writer, lambda: None) == own
    record(writer.name, dict(own, unit=writer.name))
    both = study.fit(tmp_path, readers.name, readers, lambda: None)
    assert calls == [("first", 0.), ("second", 0.), ("first", 1.), ("second", 1.)]
    assert both["kept"] == {"writer": 0, "readers": 2} and both["readersKeptWriterGone"] == ["first", "second"]
    assert both["margins"] == {"lead": .1, "corrected": .15, "adds": .2}


def test_vote_calibration_uses_first_recovered_plant_at_each_prevalence():
    from w39_week42_topup_vote_cal import margins

    rows = []
    for rate, cutoff in ((.05, 1.5), (.1, 1.2)):
        for odds, beta in ((1., 0.), (1.1, .08), (1.2, .19), (1.5, .4), (2., .7)):
            met = .8 if odds >= cutoff else .75
            rows.append({"world": "PRAISE", "prev": rate, "covs": 1, "N_REP": 20,
                         "odds_planted": odds, "met": 1. if odds == 1. else met, "med_beta": beta})
    result = margins(list(reversed(rows)))
    assert result["0.05"]["logOddsMargin"] == .4 and result["0.10"]["logOddsMargin"] == .19
    assert all(cell["met"] == 16 for cell in result.values())
    with pytest.raises(ValueError, match="grid"):
        margins(rows[1:])
    for row in rows:
        row["met"] = 0
    assert margins(rows) == {"0.05": None, "0.10": None}

def test_paired_lag_draws_match_supplied_operator_and_zero_identity(tmp_path):
    import zipfile

    from w39_week42_topup_lag import corrected, operator, paired, writer_draws

    bundle = Path(__file__).resolve().parents[1] / "docs/exchange/PREFLIGHT_2026-12-12.zip"
    path = tmp_path / "bundle43/ops/op_lead.py"
    path.parent.mkdir(parents=True)
    with zipfile.ZipFile(bundle) as archive:
        name, = [n for n in archive.namelist() if n.endswith("ops/op_lead.py")]
        path.write_bytes(archive.read(name))
    op = operator(tmp_path)
    rng = np.random.default_rng(178)
    people = np.repeat(np.arange(60), 2)
    folds = people % 5
    score = rng.normal(size=len(people))
    reading = score + rng.normal(size=len(people))
    plain = rng.normal(size=(len(people), 2))
    draws = writer_draws(people, 10, 40)
    assert np.array_equal(draws[:, 1::2], draws[:, ::2] + 1)
    point, values = corrected(op, score, reading, plain, [1., .9], people, folds, draws)
    ref = op.run(score, reading, plain, group=people, folds=folds, rel_b=[1., .9], seed=10, B=40, n_shuffle=0)
    original = ref["mean"]["lead_corrected"]
    assert np.allclose([point, *np.quantile(values, [.025, .975])], [original["est"], original["lo"], original["hi"]])
    same = paired(op, score, score, reading, plain, people, folds, .9, seed=10, n_draws=40)
    assert same["zeroDraws"] == 40 and same["lo"] == same["hi"] == 0


def test_lag_gate_counts_positive_recovery_and_both_nulls():
    from w39_week42_topup_lag_worlds import conditions, gate

    cells = {name: {"worlds": 20, "positive": 0} for name in conditions()}
    cells["forward-0.2"]["positive"] = 16
    assert gate(cells)["passed"] and gate(cells)["smallestDetected"] == .2
    cells["stable"]["positive"] = 2
    assert not gate(cells)["passed"]
    cells["stable"]["positive"] = 1
    cells["forward-0.2"]["positive"] = 15
    assert not gate(cells)["passed"]


def test_failed_lag_calibration_closes_before_loading_any_worry_panel(tmp_path):
    import word_table_lane as lane
    from w39_week42_topup_lag import measured_waves
    from w39_week42_topup_lag_worlds import conditions, gate

    cells = {name: {"worlds": 20, "positive": 0} for name in conditions()}
    receipt = tmp_path / "cards/TP178-cal/result.json"
    receipt.parent.mkdir(parents=True)
    lane.write(receipt, {"cells": cells, "gate": gate(cells)})
    with pytest.raises(ValueError, match="passing TP178 calibration"):
        measured_waves(tmp_path, tmp_path, lambda: None)


def test_transition_arms_keep_original_people_folds_and_scoring_order(tmp_path, monkeypatch):
    import w39_week42_topup_lag as lag

    current = np.arange(20)
    people = np.repeat(np.arange(10), 2)
    panel = (current, current + 1, current[:, None], current[:, None], people, people % 5)
    observed = []

    def compare(op, now, later, reading, plain, groups, folds, agreement, **kw):
        np.testing.assert_array_equal(later, now + 1)
        np.testing.assert_array_equal(groups, people[now])
        np.testing.assert_array_equal(folds, groups % 5)
        if kw["later_plain"] is not None:
            np.testing.assert_array_equal(kw["later_plain"][:, -1], now)
        observed.append((list(now), kw["repeat"]))
        return {"difference": 0.1}

    monkeypatch.setattr(lag, "paired", compare)
    tests = {"from-1": (slice(0, None, 2), None), "from-2": (slice(1, None, 2), None),
             "pooled": (slice(None), 1.0)}
    def run(pin):
        return lag.measure_arms(None, panel, 0.9, tests, {"parent": pin}, tmp_path, lambda: None)

    assert run("first") == run("first")
    assert observed == [(list(current[::2]), None), (list(current[1::2]), None), (list(current), 1.0)]
    with pytest.raises(ValueError, match="another source"):
        run("second")
