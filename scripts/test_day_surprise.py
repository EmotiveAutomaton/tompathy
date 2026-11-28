"""Verify independent profiles, held-out fits, tied ratings and the sentence join on fixed fixtures."""

import hashlib
import io
import json
import tarfile

import numpy as np
import pytest
from day_cpu import differences
from day_surprise_a import build
from day_surprise_b import calculate
from day_transfer_rows import row_reader


@pytest.mark.parametrize("constant", [False, True])
def test_two_surprise_calculations_with_ties_and_incomplete_ratings(constant):
    rng = np.random.default_rng(75)
    n = 800
    kw = np.array(["joy", "pride", "anger", "surprise", "fear"])
    group = np.tile(np.arange(5), n // 5)
    rng.shuffle(group)
    person = np.arange(n) // 4
    target = group == 3
    scores = rng.normal(size=(n, 10)) + rng.normal(size=(5, 10))[group] * 0.35
    scores[:, 0] += 2 * target
    if constant:
        scores[:, 8] = 0
    lens = rng.integers(0, 5, n)
    rating = np.clip(np.rint(2 + 2 * target + rng.normal(size=n)), 1, 5)
    human = np.clip(np.rint(rating + rng.normal(size=n)), 1, 5)
    human[::17] = np.nan
    sentence = rng.random(lens.sum())
    end = np.cumsum(lens)
    for i in np.flatnonzero(target & (lens >= 2)):
        sentence[end[i] - 1] += 3
    d = {
        "word": kw[group],
        "writer": person,
        "score": scores,
        "reader": rating,
        "human": human,
        "fold": person % 5,
        "channel": np.array(["SEEKING"] + [f"c{i}" for i in range(9)]),
        "length": lens,
        "seeking": sentence,
    }
    a = build(d, "envent", lambda: None, 45)
    b = calculate(d, "envent", lambda: None, 45)
    assert not differences(a, b)
    json.dumps([a, b], allow_nan=False)
    assert a["laterPosition"]
    if constant:
        assert a["nearestPositive"] is None and a["nearestWords"] == []
        assert a["nearest"]["value"] is None and a["threeNearest"]["interval"] is None
        assert a["profile"]["c7"]["value"] is None
        kept = {k: a[k] for k in ("auc", "correlation")}
        assert build(d, "envent", lambda: None, 45, saved_ratings=kept) == a
    else:
        assert a["nearestPositive"]
    assert a["auc"]["reader"]["suddenness"]["value"] > 0.80
    assert a["pairedRatings"] == int(np.isfinite(human).sum())


def test_read_original_tar_bytes(tmp_path):
    file = tmp_path / "example.tgz"
    with tarfile.open(file, "w:gz") as archive:
        for i in range(3):
            row = b'{"i":' + str(i).encode() + b"}"
            item = tarfile.TarInfo(f"B/row-{i}")
            item.size = len(row)
            archive.addfile(item, io.BytesIO(row))
    pin = hashlib.sha256(file.read_bytes()).hexdigest()
    with row_reader(file, pin, "B/row-") as take:
        for i in range(3):
            raw = b'{"i":' + str(i).encode() + b"}"
            assert take(f"B/row-{i}", hashlib.sha256(raw).hexdigest()) == {"i": i}
    with (
        pytest.raises(ValueError, match="differs"),
        row_reader(file, pin, "B/row-") as take,
    ):
        take("B/row-0", "0" * 64)
