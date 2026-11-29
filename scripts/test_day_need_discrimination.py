import day_need_discrimination_inputs as stage
import numpy as np
import pytest
from day_cpu import differences
from day_need_discrimination import layout, measure, ranks
from day_need_discrimination_check import measure as other
from day_need_discrimination_check import wins
from day_need_discrimination_inputs import positions


def test_unqualified_reader_produces_provenance_only(tmp_path, monkeypatch):
    calls = []

    def released(card):
        calls.append(card)
        return "registered", {}, {"combined": {"need": {"tier": "unused"}}}

    monkeypatch.setattr(stage, "verified", released)
    source, tables = stage.run(tmp_path, lambda: None)
    assert calls == ["TP88-bw"]
    assert source["DX"] == "unused"
    assert tables == [{"DX": "unused", "panels": {}}] * 2
    assert {f.name for f in tmp_path.iterdir()} == {
        "build-a.json",
        "build-b.json",
        "input.json",
    }


def test_ties_and_only_same_word_comparisons():
    # The first word contributes one tie and one win. The second has two losses.
    score = np.array([[1.0], [1.0], [0.0], [20.0], [25.0], [25.0]])
    word = np.repeat([0, 1], 3)
    y = np.array([0, 7, 7, 0, 7, 7])
    strata, cells = layout(y, word, 2)
    assert ranks(score, strata, cells)["competence"][0] == 0.375
    tally, pairs = wins(score, word, y, [0])
    assert (tally.item(), pairs.item()) == (3, 4)
    _, empty = layout(y, word, 3)
    assert empty == {}


def test_both_full_tables_and_individual_rotations():
    rng = np.random.default_rng(51)
    x = rng.normal(size=(81, 6))
    x[15] = x[3]
    tags = rng.normal(size=(19, 6))
    word = np.tile(np.arange(3), 27)
    y = np.resize(np.array([-1, 0, 1, 2, 3, 4, 5, 6, 7]), 81)
    banks = []
    tables = []
    for fn in (measure, other):
        bank = []
        tables.append(
            fn(
                x,
                tags,
                word,
                y,
                lambda: None,
                lambda i, rows, bank=bank: bank.append(
                    {k: v.tolist() for k, v in rows.items()}
                ),
                rotations=4,
                minimum=9,
            )
        )
        banks.append(bank)
    assert differences(*tables) == differences(*banks) == []
    assert tables[0]["romance"]["named"] == 9
    assert "romance" in tables[0]["romance"]["scores"]
    assert "savings" in tables[0]["money"]["scores"]
    assert "savings" not in tables[0]["body"]["scores"]


def test_no_comparable_pairs_and_exact_identifier_alignment():
    np.testing.assert_array_equal(
        positions(["c", "a", "b"], ["b", "c", "a"]), [1, 2, 0]
    )
    with pytest.raises(ValueError, match="membership"):
        positions(["a", "a"], ["a", "b"])
    x = np.random.default_rng(8).normal(size=(8, 4))
    tag = np.random.default_rng(7).normal(size=(19, 4))
    group = np.repeat([0, 1], 4)
    for fn in (measure, other):
        r = fn(x, tag, group, group, lambda: None, lambda *_: None, 3, 4)
        assert r["competence"] == {
            "named": 4,
            "eligible": True,
            "pairs": 0,
            "scores": {},
        }


def test_resume_reuses_the_trained_and_saved_rotations(monkeypatch):
    import day_need_discrimination as primary

    rng = np.random.default_rng(31)
    args = (
        rng.normal(size=(80, 8)),
        rng.normal(size=(19, 8)),
        np.arange(80) % 3,
        np.arange(80) % 8,
        lambda: None,
    )
    saved = {}
    expected = measure(*args, lambda i, v: saved.update({i: v}), rotations=4, minimum=4)
    head = primary.heads
    calculated = []

    def remaining(tag, card, family, index):
        assert index >= 2
        calculated.append(index)
        return head(tag, card, family, index)

    monkeypatch.setattr(primary, "heads", remaining)
    result = measure(
        *args,
        lambda *_: None,
        rotations=4,
        minimum=4,
        restored={k: v for k, v in saved.items() if k < 2}.get,
    )
    assert result == expected and calculated == [2, 3]
    with pytest.raises(ValueError, match="Saved orientation"):
        measure(
            *args,
            lambda *_: None,
            rotations=1,
            minimum=4,
            restored=lambda _: {"competence": np.array([float("nan")])},
        )
