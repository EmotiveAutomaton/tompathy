"""Constructed signals only. Do not use archive labels to choose the operator."""

import hashlib
import io
import wave
import zipfile

import numpy as np
import pytest
import r46_vocal as v


def pcm(ch=1, cancel=False):
    a = np.arange(4410, dtype="<i2")
    stream = io.BytesIO()
    with wave.open(stream, "wb") as out:
        out.setparams((ch, 2, 44100, 0, "NONE", ""))
        out.writeframes(
            (a if ch == 1 else np.stack((a, -a if cancel else a), 1)).tobytes()
        )
    blob = stream.getvalue()
    return blob, {
        "channels": ch,
        "frames": len(a),
        "rate_hz": 44100,
        "bits": 16,
        "bytes": len(blob),
        "sha256": hashlib.sha256(blob).hexdigest(),
    }


def test_pcm_and_cancellation():
    m, x = v.decode(*pcm())
    s, y = v.decode(*pcm(2))
    assert len(x) == 1600 and np.array_equal(x, y) and s != m
    with pytest.raises(ValueError, match="cancelled"):
        v.decode(*pcm(2, True))


@pytest.mark.parametrize(
    "field,value", [("bits", 8), ("channels", 2), ("frames", 1), ("sha256", "0" * 64)]
)
def test_header(field, value):
    blob, row = pcm()
    with pytest.raises(ValueError):
        v.decode(blob, {**row, field: value})


def test_equal_groups_and_no_singletons():
    # 40 measurements on one axis, two on the other, distinct group means.
    x = np.asarray([[1, 7], [-1, 7]] * 20 + [[4, 1], [4, -1], [6, 7]])
    r = v.dim(x, [1] * 40 + [2, 2, 3])
    assert r["groups"] == 2 and r["used"] == 42 and np.isclose(r["dimension"], 2)
    assert np.isclose(v.dim(x[:40], [1] * 40)["dimension"], 1)
    z = np.column_stack((x[:, 0], 7 * x[:, 1], np.zeros(len(x))))
    h = v.dim(z, [1] * 40 + [2, 2, 3], standardize=True)
    assert np.isclose(h["dimension"], 2) and h["zero"] == 1


def test_repeated_audio():
    keys = ["m", "n", "m", "m", "q"]
    assert v.separate(keys, 2).tolist() == [False, True, False, False, True]
    with pytest.raises(ValueError, match="repeat"):
        v.separate(keys, 1)


def test_reuse_and_operator(tmp_path):
    dest = tmp_path / "x.npz"
    seen = []

    def score(x):
        seen.append(x)
        return np.ones(v.SHAPE, dtype="f")

    for _ in range(2):
        assert v.cached(dest, "x", "op", 1, score).shape == (13, 768)
    assert seen == [1]
    with pytest.raises(ValueError, match="Wrong"):
        v.cached(dest, "x", "other", 1, score)
    with pytest.raises(ValueError, match="Invalid"):
        v.cached(tmp_path / "bad.npz", "z", "op", 1, lambda _: np.full(v.SHAPE, np.nan))
    assert not (tmp_path / "bad.npz").exists()


def test_projection_without_outcomes(tmp_path):
    f = tmp_path / "x.npz"
    np.savez(
        f,
        speaker_token=["a", "a", "b", "b", "b"],
        features=[[1, 0], [-1, 0], [0, -2], [0, 2], [0, np.nan]],
        feature_names=["u", "v"],
    )
    x = v.projection(
        lambda _: f, {"rows": 5, "fields": 2, "speakers": 2, "missing": {"v": 1}}
    )
    assert x["incomplete"] == 1 and x["geometry"]["used"] == 4
    assert np.isclose(x["geometry"]["dimension"], 2)


def test_archive_to_layer_table(tmp_path):
    blob, row = pcm()
    rows = []
    with zipfile.ZipFile(tmp_path / "waveforms.zip", "w") as z:
        for i in range(6):
            x = blob[:-2] + bytes([0, max(1, i)])
            name = f"{i}.wav"
            z.writestr(name, x)
            rows.append(
                {
                    **row,
                    "member": name,
                    "speaker_token": str(i // 2),
                    "format": "PCM",
                    "sha256": hashlib.sha256(x).hexdigest(),
                }
            )
    fields = list(rows[0])
    (tmp_path / "wav_manifest.csv").write_text(
        ",".join(fields)
        + "\n"
        + "".join(",".join(str(r[k]) for k in fields) + "\n" for r in rows)
    )
    done = []

    def score(x):
        done.append(1)
        return np.full(v.SHAPE, len(done), dtype="f")

    r = v.analyze(
        "C3",
        lambda p: tmp_path / p,
        {
            "records": 6,
            "speakers": 3,
            "rates_hz": {"44100": 6},
            "schemaRepeatCount": 1,
            "archivePin": "synthetic",
        },
        tmp_path,
        "op",
        score,
        lambda: None,
        lambda n: None,
    )
    assert len(done) == 5 and r["excludedRepeats"] == 2
    assert len(r["layers"]) == 13 and all(
        item["groups"] == 2 and np.isclose(item["dimension"], 1) for item in r["layers"]
    )
