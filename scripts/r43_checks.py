"""No records, no research models. Exercise packet B on synthetic arrays."""

import hashlib
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

import numpy as np
import r43_ballot
import r43_follow
import r43_tempo
import r43_trade


def nothing():
    pass


def follow_fixture():
    n = 30
    # Each speaker's first 20 messages include three interruptions. A fourth
    # has its response outside the first 20, so must never change a feature.
    blocks = 25
    u = np.repeat(np.arange(n), blocks)
    t = np.tile(np.r_[np.arange(20) * 100, 1900 + 200 * 86400, 50, 150, 250, 1950], n)
    p = np.full(n * blocks, -1)
    rating = np.full(n * blocks, np.nan)
    incidents = []
    for person in range(n):
        pos = person * blocks
        u[pos + 21 : pos + 25] = n + person
        if person % 2:
            t[pos + 20] += 200 * 86400
        for j, offset in enumerate((0, 1, 2, 19)):
            k = pos + 21 + j
            p[k] = pos + offset
            rating[k] = 1
            incidents.append((pos + offset, k, pos + offset + 1, 0))
    d = {"u": u, "t": t, "p": p, "rating": rating, "ten": np.zeros((len(t), 10))}
    d["ten"][20::blocks, 5] = 50
    z = {"ix": np.array(incidents).T, "tempo": np.zeros((len(t), 4))}
    with tempfile.TemporaryDirectory() as temp:
        r = r43_follow.bind(Path(temp), d, {"cut": 2}, z, nothing)
        assert (
            r["atRisk"] == n
            and r["three"] == n
            and not r["passed"]
            and r["withinWindow"] == 0.5
        )
        x = np.load(Path(temp) / "TP242-early.npy", allow_pickle=False)
        assert np.all(x[:, 1] == 3) and not x[:, 3:5].any()
    g = np.random.default_rng(352)
    x = g.normal(size=(600, 5))
    result, _ = r43_follow.compare(x, (x[:, 3] > 0).astype(float), "fixture")
    assert result["screen"]
    z = x.copy()
    z[:, 3:] = 0
    result, _ = r43_follow.compare(z, (x[:, 3] > 0).astype(float), "empty")
    assert not result["screen"] and abs(result["gain"][0]) < 1e-8


def negotiation_fixture():
    import itertools

    combos = np.array(list(itertools.product(range(6), repeat=2)))
    p = np.eye(6)[combos]
    splits = r43_trade.propose(p)
    for pair, left in zip(combos, splits, strict=True):
        a, b = r43_trade.WEIGHTS[pair]
        assert (a @ left) * (b @ (3 - left)) == max(
            (a @ v) * (b @ (3 - v)) for v in r43_trade.SPLITS
        )


def reply_fixture():
    """Only completed replies count, including when the worker has moved on."""
    keys = [f"synthetic-{i}" for i in range(20001)]
    with tempfile.TemporaryDirectory() as temp:
        arm = Path(temp)
        hashes = hashlib.sha256()
        with (arm / "rows.jsonl").open("wb") as stream:
            for i, key in enumerate(keys[:20000]):
                row = {
                    "id": key,
                    "index": i,
                    "binding": r43_follow.A_PROTOCOL,
                    "values": [2] * 8 if i else None,
                }
                line = (json.dumps(row) + "\n").encode()
                stream.write(line)
                hashes.update(line)
                if i == 2945:
                    first_hour = hashes.hexdigest()
            stream.write(b"this non-reply must never be read")

        def run(rows, hour, valid):
            (arm / "progress.json").write_text(
                json.dumps({"rows": rows, "total": len(keys), "valid": valid}),
                encoding="utf8",
            )
            with patch.object(r43_follow, "A_FIRST_HOUR", hour):
                return r43_follow.reply_prefix(arm, keys, 20000, nothing)

        for rows, hour, valid in (
            (19999, first_hour, 19998),
            (20000, first_hour, 20000),
            (20000, "changed", 19999),
        ):
            try:
                run(rows, hour, valid)
            except ValueError:
                pass
            else:
                raise AssertionError("Invalid reply prefix accepted")
        expected = {"prefix": 20000, "valid": 19999, "pin": hashes.hexdigest()}
        for rows in (20000, 20001):
            lookup, proof = run(rows, first_hour, rows - 1)
            assert (
                proof == expected and keys[0] not in lookup and keys[-1] not in lookup
            )


def ballot_boundary_fixture():
    decline = "." * 160 + "I cannot"
    rows = [
        {"a": decline, "b": "yes", "finish": [int(i % 5 == 0), 0]} for i in range(20)
    ]
    assert len(r43_ballot.rule(rows, nothing)[-1]) == 1
    rows[1]["finish"][0] = None
    assert len(r43_ballot.rule(rows, nothing)[-1]) == 2
    marks = np.tile([[1, 0], [0, 1], [np.nan, 1]], (22, 1))
    route = np.zeros_like(marks)
    route[1::3, 1] = 1
    out = r43_ballot.contest(
        np.zeros(len(marks)), marks, {"route": route}, "made-route"
    )
    assert out["all"][:2] == [44, 0.5]
    assert out["route"]["difference"] == [1.0, 1.0, 1.0]


def ballot_model_fixture():
    # Exercise the historical fitter at the real split boundary, with
    # synthetic votes only. A missing position cannot count as a no.
    from scipy.sparse import csr_matrix

    n = 20160
    g = np.random.default_rng(4243)
    z = g.integers(2, size=n)
    questions = np.column_stack([z, 1 - z]).astype(float)
    meta = np.column_stack(
        [z, np.ones(n, int), np.zeros(n, int), np.arange(n), np.zeros((n, 2), int)]
    )
    questions[-1, 0] = np.nan
    meta[-2, 0] = -1
    meta[-3, 2] = 1
    meta[-4, 1] = 0
    source = {"d": np.zeros((n, 2)), "r": np.zeros((n, 2)), "m": meta}
    with (
        tempfile.TemporaryDirectory() as temp,
        patch("w39_dec19c_policy.design", return_value=(csr_matrix((n, 3)), meta)),
    ):
        out = r43_ballot.model(None, Path(temp), source, questions, nothing)
        assert out["counts"] == [16000, 4000, 156] and out["gain"][1] > 0.5
        with np.load(Path(temp) / "TP239-losses.npz", allow_pickle=False) as f:
            assert np.array_equal(f["rows"], np.arange(20000, n - 4))


if __name__ == "__main__":
    r43_tempo.fixture()
    r43_ballot.fixture()
    ballot_boundary_fixture()
    ballot_model_fixture()
    reply_fixture()
    negotiation_fixture()
    follow_fixture()
    assert r43_follow.sampled_lengths(np.full(500, 320), "sample")[-1] == 250
    assert r43_follow.sampled_lengths(np.arange(320), "sample").sum() == 250
    print(
        "Splitter, ballot thresholds, reply prefix, all 36 order pairs, early cutoff, floor and gain checks passed."
    )
