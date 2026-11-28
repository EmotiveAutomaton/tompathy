"""Check the two TP83 estimators before using real reports."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from day_cpu import differences
from day_doing_a import build
from day_doing_b import calculate


def test_agree_on_known_effect_and_ignore_tag_direction():
    rng = np.random.default_rng(8)
    writer = np.repeat(np.arange(60), 8)
    n = len(writer)
    word = np.array(["pride", "joy", "relief", "trust"] * (n // 4))
    rating = rng.integers(1, 6, n).astype(float)
    rose = rng.integers(0, 2, n).astype(float)
    overlap = 8 * rose + rng.normal(size=n)
    signal = rating + rng.normal(0, 0.08, n)
    x = np.column_stack([overlap, signal, rng.normal(size=n)])
    d = {
        "x": x,
        "tagWeights": np.array([[1.0, 0.0, 0.0], [2.0, 0.0, 0.0]]),
        "prideWeight": np.array([4.0, 1.0, 0.0]),
        "plain": overlap + signal,
        "standingTags": np.tile(overlap[:, None], (1, 6)),
        "rose": rose,
        "own": rating,
        "fitted": rng.random(n) < 0.15,
        "word": word,
        "writer": writer,
        "draws": rng.integers(0, 60, size=(40, 60)),
    }
    d["own"][4] = np.nan
    d["rose"][7] = np.nan
    a = build(d, "envent", lambda: None)
    b = calculate(d, "envent", lambda: None)
    assert differences(a, b) == []
    assert a["all"]["reports"] == n - 2
    assert a["outsideFit"]["reports"] == np.sum(np.isfinite(rating + rose) & ~d["fitted"])
    assert a["verdict"]["ownPositive"] and not a["verdict"]["ownInsideMargin"]
    assert a["outsideFit"]["estimates"]["own"]["interval"][0] > 0.9
    assert abs(a["all"]["estimates"]["standing"]["value"]) < 0.03
    assert a["all"]["estimates"]["highRose"]["value"] > a["all"]["estimates"]["lowRose"]["value"]
