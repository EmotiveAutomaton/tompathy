"""TP287. Source-free sampling plan and workstation-only, blind temporal joins.

Every draw is fixed by the signed length index and grouping keys. Acoustic
measurements and activation scores are deliberately absent from the sampler.
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

import word_table_lane as lane
from r49_lock import seed
from r49_partner import split
from r49_scrub import assign
from r49_studio import ticks


@dataclass(frozen=True)
class Population:
    rows: np.ndarray
    lengths: np.ndarray
    groups: np.ndarray
    folds: np.ndarray
    scripts: np.ndarray | None = None
    halves: np.ndarray | None = None

    def validate(self):
        fields = (self.rows, self.lengths, self.groups, self.folds)
        n = len(self.rows)
        if not n or any(a.shape != (n,) or a.dtype.kind not in "iu" for a in fields):
            raise ValueError("invalid length index")
        if (
            np.any(self.rows < 0)
            or np.any(self.lengths < 0)
            or len(np.unique(self.rows)) != n
        ):
            raise ValueError("repeated source or invalid count")
        if set(self.folds) != set(range(5)) or len(
            set(zip(self.groups, self.folds))
        ) != len(set(self.groups)):
            raise ValueError("invalid component split")
        if (self.scripts is None) != (self.halves is None):
            raise ValueError("incomplete script key")
        if self.scripts is not None:
            if (
                self.scripts.shape != (n,)
                or self.halves.shape != (n,)
                or set(self.halves) != {0, 1}
                or len(set(zip(self.scripts, self.halves))) != len(set(self.scripts))
            ):
                raise ValueError("invalid script halves")


def partition(panel, fold, half=None):
    """Separate actors and scripts before seeing any test data."""
    panel.validate()
    if fold not in range(5) or (half is None) != (panel.scripts is None):
        raise ValueError("missing or unexpected script half")
    test = panel.folds == fold
    inner = panel.folds == (fold + 1) % 5
    fit = ~(test | inner)
    if half is not None:
        if half not in (0, 1):
            raise ValueError("bad script partition")
        available = panel.halves != half
        keys = np.unique(panel.scripts[available])
        if len(keys) < 2:
            raise ValueError("need distinct fit and tuning scripts")
        # Index keys only. Do not optimize which words to hold out on the measurements.
        reserved = sorted(keys, key=lambda s: seed(f"TP287:inner:{fold}:{half}:{s}"))[
            : max(1, len(keys) // 3)
        ]
        tuning = np.isin(panel.scripts, reserved)
        fit &= available & ~tuning
        inner &= available & tuning
        test &= ~available
    if not all(np.any(g) for g in (test, inner, fit)):
        raise ValueError("empty partition")
    return fit, inner, test


def draw(panel, which, key, per_component=96):
    """Draw distinct ticks without replacement from a concatenated component clock."""
    if which.shape != panel.rows.shape or which.dtype != bool or per_component <= 0:
        raise ValueError("invalid draw specification")
    items = []
    for group in np.unique(panel.groups[which]):
        i = np.flatnonzero(which & (panel.groups == group))
        i = i[np.argsort(panel.rows[i], kind="stable")]
        edges = np.r_[0, np.cumsum(panel.lengths[i], dtype=np.int64)]
        if edges[-1] <= 0:
            raise ValueError("empty component clock")
        rng = np.random.default_rng(seed(f"{key}:component:{group}"))
        raw = rng.choice(
            edges[-1], size=min(int(edges[-1]), per_component), replace=False
        )
        loc = np.searchsorted(edges, raw, side="right") - 1
        tick = raw - edges[loc]
        idx = i[loc]
        assert (tick >= 0).all() and (tick < panel.lengths[idx]).all()
        script = np.full(len(idx), -1) if panel.scripts is None else panel.scripts[idx]
        items.append(
            np.column_stack((panel.rows[idx], tick, panel.groups[idx], script))
        )
    result = np.vstack(items).astype(np.int64)
    assert len(np.unique(result[:, :2], axis=0)) == len(result)
    return result[np.lexsort((result[:, 1], result[:, 0]))]


def plan(panel, tag, fold, half=None):
    roles = ("fit", "tune", "test")
    parts = partition(panel, fold, half)
    pieces = {
        k: draw(panel, v, f"TP287:uniform:{tag}:{fold}:{half}:{k}")
        for k, v in zip(roles, parts, strict=True)
    }
    for a, b in (("fit", "test"), ("fit", "tune"), ("tune", "test")):
        for col in (2, 3) if half is not None else (2,):
            if np.intersect1d(pieces[a][:, col], pieces[b][:, col]).size:
                raise ValueError("overlapping component or carrier")
    return pieces


def identify(root, tag, inventory, audit, check):
    """Recover prior numeric indices only. Do not even load emotion or vote arrays."""
    if tag in ("crema", "C3b"):
        p = root / "scrub" / audit["binding"] / (tag + ".npz")
        assert lane.pin(p) == audit["studios"][tag]["summary"]
        with np.load(p, allow_pickle=False) as f:
            i, g, c = [f[key] for key in ("index", "person", "carrier")]
        assert np.array_equal(
            i, [j for j, (_, _, n) in enumerate(inventory) if n >= 4000]
        )
        return Population(
            i,
            np.array([inventory[j][2] // 4000 for j in i]),
            g,
            assign(g, 5, tag + ":actor"),
            c,
            assign(c, 2, tag + ":script"),
        )
    if tag == "seamless":
        from r47_laugh import roster

        _, records, ids = roster(root, check)
        assert len(records) == len(inventory) == 1652
        first = [ids[r["key"]] for r in records if ids[r["key"]][2]]
        names = {g: i for i, g in enumerate(sorted({v[1] for v in first}))}
        if len(first) != 481 or len(names) != 27:
            raise ValueError("changed first-person coverage")
        i = np.array([a for a, _, _ in first])
        g = np.array([names[v] for _, v, _ in first])
        return Population(
            i, np.array([inventory[j][2] // 4000 for j in i]), g, split(g)
        )
    if tag == "C3":
        from r46_vocal import manifest, separate
        from r46_vocal_source import projected
        from r49_units import bank, prior, source

        old, inputs = bank(root)
        info = inputs[tag]
        p = old / "tp273-wave13/C3.json"
        assert lane.pin(p) == prior(root, "TP287-bind")["core"][tag]["index"]
        rows = projected(manifest(source().parent, info["proof"])("wav_manifest.csv"))
        original = lane.read(p)
        assert [v["sha256"] for v in rows] == [v[0] for v in original]
        keep = separate([v[1] for v in original], info["intake"]["schemaRepeatCount"])
        who = [v["speaker_token"] for v, k in zip(rows, keep, strict=True) if k]
        _, g = np.unique(who, return_inverse=True)
        assert len(who) == len(inventory) == 1085 and len(set(g)) == 11
        return Population(
            np.arange(len(g)),
            np.array([v[2] // 4000 for v in inventory]),
            g,
            assign(g, 5, tag + ":actor"),
        )
    raise ValueError("no independent nested role for this panel")


def materialize(directory, inventory, addresses, check):
    """Check the signed row and reassemble exactly the requested bins, including quiet ones."""
    if len(addresses) == 0 or np.any(np.diff(addresses[:, 0]) < 0):
        raise ValueError("invalid or unsorted addresses")
    n = len(addresses)
    low = np.empty((n, 3072), "f")
    high = np.empty_like(low)
    form = np.empty((n, 3))
    voice = np.empty(n, bool)
    burst = np.empty(n)
    start = 0
    for i, count in zip(*np.unique(addresses[:, 0], return_counts=True), strict=True):
        check()
        if not 0 <= i < len(inventory):
            raise ValueError("source index out of range")
        part = slice(start, start + count)
        t = addresses[part, 1]
        sig, pin, samples = inventory[i]
        p = Path(directory) / f"{i:05}.npz"
        if np.any(t < 0) or np.any(t >= samples // 4000) or len(np.unique(t)) != count:
            raise ValueError("tail, duplicate or missing tick")
        if lane.pin(p) != pin:
            raise ValueError("input changed")
        with np.load(p, allow_pickle=False) as f:
            assert f["signature"].item() == sig and f["samples"].item() == samples
            a = f["acoustic"][t]
            pair = np.column_stack((2 * t, 2 * t + 1)).ravel()
            lo, hi, ff = ticks(f["states"][pair], f["support"][pair], a)
        low[part], high[part], form[part] = lo, hi, ff
        voice[part] = (a[:, 3] >= 0.5) & (a[:, 20] < 0.5)
        burst[part] = a[:, 16]
        start += count
    assert start == n
    return dict(low=low, high=high, form=form, voiced=voice, burst=burst)
