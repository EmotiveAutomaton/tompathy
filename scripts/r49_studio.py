"""TP287. Workstation-only signed joins and 250 ms summaries for the scrub audit."""

import hashlib
from pathlib import Path
import zipfile

import numpy as np

import word_table_lane as lane
from r49_units import bank, source, prior

VOTES = "9363f0ca88c6ecf5dd649e1d4268c59069cca724a44b3d8fdce3ccd0d729e69a"
TESS_LIST = "f20df9fb6c6ec098d2bd3cffcd5f438bd539bc177167911f3773f018cb21c99e"
LABELS = ("angry", "disgust", "fear", "happy", "neutral", "sad", "surprise")
CREMA = ("ANG", "DIS", "FEA", "HAP", "NEU", "SAD")
FIELDS = ("low", "high", "dynamic", "form", "motion", "span")


def readcols(path, names):
    import pyarrow.csv as pc

    return pc.read_csv(
        path,
        read_options=pc.ReadOptions(use_threads=False),
        convert_options=pc.ConvertOptions(
            include_columns=names, column_types={k: "string" for k in names}
        ),
    ).to_pylist()


def votes(stems, rows):
    loc = {s: i for i, s in enumerate(stems)}
    assert len(loc) == len(stems)
    counts = np.zeros((len(stems), 6), dtype="i4")
    for row in rows:
        if row["queryType"] == "1":
            stem = Path(row["clipName"]).stem
            key = row["respEmo"].strip().upper()
            assert key in tuple("ADFHNS")
            counts[loc[stem], "ADFHNS".index(key)] += 1
    return counts


def roster(root, tag, data):
    """Return numeric category/group indices. Row signatures must match the saved extraction."""
    from r46_vocal import manifest, separate

    location = source()
    identities, speakers, carriers, truth = [], [], [], []
    ratings = None
    if tag == "crema":
        d = location / "crema-d-wav-multimodal"
        with zipfile.ZipFile(d / "raw/AudioWAV.zip") as z:
            names = sorted(
                n
                for n in z.namelist()
                if n.lower().endswith(".wav") and not Path(n).name.startswith(".")
            )
        for name in names:
            person, code, emotion, _ = Path(name).stem.split("_")
            speakers.append(person)
            carriers.append(code)
            truth.append(CREMA.index(emotion))
            identities.append((hashlib.sha256(name.encode()).hexdigest(), name))
        p = d / "raw/finishedResponses.csv"
        assert lane.pin(p) == VOTES
        rows = readcols(p, ["queryType", "respEmo", "clipName"])
        assert len(rows) == 218565
        ratings = votes([Path(n).stem for n in names], rows)
        assert ratings.sum() and (ratings.sum(axis=1) > 0).all()
    elif tag == "C3b":
        old, inputs = bank(root)
        info = inputs[tag]
        p = manifest(location.parent, info["proof"])("wav_manifest.csv")
        f = old / "tp273-wave13/C3b.json"
        assert lane.pin(f) == prior(root, "TP287-bind")["core"][tag]["index"]
        history = lane.read(f)
        keep = separate(
            [pair[1] for pair in history], info["intake"]["schemaRepeatCount"]
        )
        rows = readcols(p, ["speaker_token", "sentence_code", "emotion", "sha256"])
        for i, (row, valid, pair) in enumerate(zip(rows, keep, history, strict=True)):
            assert pair[0] == row["sha256"]
            if not valid:
                continue
            identities.append((pair[1], str(i)))
            speakers.append(row["speaker_token"])
            carriers.append(row["sentence_code"])
            truth.append(LABELS.index(row["emotion"].casefold()))
    elif tag == "tess":
        p = location / "tess-e8h2mf/wav_manifest.csv"
        assert lane.pin(p) == TESS_LIST
        rows = readcols(p, ["member", "word", "emotion", "sha256"])
        for row in rows:
            identities.append((row["sha256"], row["member"]))
            carriers.append(row["word"].casefold())
            truth.append(
                6 if row["emotion"] == "ps" else LABELS.index(row["emotion"].casefold())
            )
        # The transfer unit is the word. Never infer or model a speaker effect on TESS.
        speakers = ["external"] * len(rows)
    else:
        raise ValueError("Not a studio transfer source")
    expected = {"crema": (7404, 91, 12), "C3b": (6996, 20, 10), "tess": (2800, 1, 200)}
    assert (len(truth), len(set(speakers)), len(set(carriers))) == expected[tag]
    prefix = data["operator"] + data["weights"] + tag
    signatures = [
        hashlib.sha256((prefix + i + n).encode()).hexdigest() for i, n in identities
    ]
    return dict(
        person=np.unique(speakers, return_inverse=True)[1],
        y=np.array(truth),
        carrier=np.unique(carriers, return_inverse=True)[1],
        votes=ratings if ratings is not None else np.zeros((len(truth), 0), int),
    ), signatures


def ticks(states, support, acoustic):
    """Weight adjacent 125 ms bins by their real frame counts. Never promote a tail."""
    n = len(acoustic)
    counts = support[: 2 * n].astype(float).reshape(n, 2)
    mass = counts.sum(1)
    assert np.all(mass > 0) and np.all(counts >= 0)
    weights = (counts / mass[:, None]).astype("f")

    def pool(a):
        v = states[: 2 * n, a : a + 4, :].reshape(n, 2, 3072)
        return np.einsum("ijk,ij->ik", v, weights)

    return pool(2), pool(8), acoustic[:, 4:7].astype(float)


def summarize(low, high, form):
    """Static features, movement about the segment mean and voiced formant motion."""
    n = len(low)
    assert n >= 1 and len(high) == len(form) == n
    valid = (form > 0).all(1)
    f = form[valid]
    ff = f.mean(0) if len(f) else np.full(3, np.nan)
    movement = np.sqrt(f.var(axis=0).mean()) if len(f) > 1 else np.nan
    low0 = low.mean(0, dtype=float)
    # The centered first moment retains direction. Averaging a centered series would vanish.
    positions = np.linspace(-1, 1, n) if n > 1 else np.zeros(n)
    d = low - low0
    delta = np.r_[np.sqrt(np.mean(d * d, axis=0)), positions @ d / n]
    sf = (
        np.r_[f.std(0), positions[valid] @ (f - ff) / len(f)]
        if len(f) > 1
        else np.full(6, np.nan)
    )
    return (low0, high.mean(0, dtype=float), np.r_[delta, sf], ff, movement, n)


def safe_stop(start, stop, samples):
    """An offline eight-second attention block is usable only after its last sample."""
    assert 0 <= start < stop <= samples // 4000
    return stop if 4000 * stop == samples else max(start, (stop // 32) * 32)


def arrays(n):
    return dict(
        low=np.empty((n, 3072), "f"),
        high=np.empty((n, 3072), "f"),
        dynamic=np.empty((n, 6150), "f"),
        form=np.empty((n, 3), "f"),
        motion=np.empty(n, "f"),
        span=np.empty(n, "i4"),
    )


def build(root, tag, data, check, matched=None):
    directory = root / "wave125" / tag
    assert lane.pin(directory / "index.json") == data["panels"][tag]["index"]
    index = lane.read(directory / "index.json")
    if tag == "seamless":
        rows = {}
        for j, (i, _, a, b) in enumerate(matched["keys"]):
            stop = safe_stop(a, b, index[i][2])
            if stop > a:
                rows.setdefault(i, []).append((j, a, stop))
        eligible = np.asarray([j for items in rows.values() for j, _, _ in items])
        assert len(eligible) and np.all(np.diff(eligible) > 0)
        select = dict(index=eligible)
        pieces = ((i, items) for i, items in rows.items())
        count = len(eligible)
    else:
        select, sigs = roster(root, tag, data)
        assert [x[0] for x in index] == sigs
        good = np.array([i for i, (_, _, n) in enumerate(index) if n >= 4000])
        select = {k: v[good] for k, v in select.items()}
        select["index"] = good
        count = len(good)
        pieces = ((i, [(i, 0, index[i][2] // 4000)]) for i in good)
    out = arrays(count)
    j = 0
    for i, items in pieces:
        if j % 32 == 0 or tag == "seamless":
            check()
        sig, h, n = index[i]
        path = directory / f"{i:05}.npz"
        assert lane.pin(path) == h
        with np.load(path, allow_pickle=False) as z:
            assert z["signature"].item() == sig and z["samples"].item() == n
            x = ticks(z["states"], z["support"], z["acoustic"])
        for row, a, b in items:
            assert select["index"][j] == row
            for k, v in zip(FIELDS, summarize(*(m[a:b] for m in x)), strict=True):
                out[k][j] = v
            j += 1
    assert j == count
    return dict(**select, **out)
