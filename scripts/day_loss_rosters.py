"""Prepare the TP84 assigned-word and already-happened loss rosters from saved readings."""

import numpy as np
from day_cpu import DAY
from day_land_ceilings import verified
from day_need import CHANGE, NEEDS
from day_need_discrimination_inputs import inputs
from rapid_cpu_dispatch import ROOT, confirmed
from rapid_head_check import bound
from rapid_sentence_data import CLASSES
from rapid_short_order import WORDS
from tompathy_engine.eval.readers.tp39 import saved
from week_pride_inputs import FROZEN, SOURCE
from word_table_lane import pin, read, write


def sentence_state(parents, when, counts):
    """A parent with only invalid answers has a different code from a valid negative."""
    if (
        len(parents) != len(when)
        or not np.isin(when, [-1, *range(len(CLASSES))]).all()
        or np.any(counts <= 0)
        or not np.array_equal(np.bincount(parents, minlength=len(counts)), counts)
    ):
        raise ValueError("Wrong original sentence counts or reader codes")
    yes = CLASSES.index("already")
    n = len(counts)
    valid = np.bincount(parents[when >= 0], minlength=n)
    positive = np.bincount(parents[when == yes], minlength=n)
    state = np.where(positive > 0, 1, np.where(valid > 0, 0, -1))
    independent = np.full(n, -1, dtype=int)
    for parent, mark in zip(parents, when, strict=True):
        if mark >= 0:
            independent[parent] = max(independent[parent], int(mark == yes))
    if not np.array_equal(state, independent):
        raise ValueError("Independent parent classifications disagree")
    return state


def align(ids, words, short_ids, short_words, states):
    indices = {k: i for i, k in enumerate(ids)}
    if (
        len(indices) != len(ids)
        or len(set(short_ids)) != len(short_ids)
        or len(short_ids) != len(states)
        or any(k not in indices for k in short_ids)
    ):
        raise ValueError("Duplicate or unbound native report key")
    order = [indices[k] for k in short_ids]
    if not np.array_equal(words[order], short_words):
        raise ValueError("Original sentence and whole-report words disagree")
    full = np.full(len(ids), -2, dtype=np.int8)
    full[order] = states
    return full


def run(out, check):
    source, panels = inputs(check, both_fields=True)
    prior, keys, _ = verified("TP82-tag-inputs-resume")
    vector_pin, raw, _ = verified("TP83")
    tag, _, _ = verified("TP84-tag")
    src = {
        "need": source,
        "keys": prior,
        "vectors": vector_pin,
        "tagComparison": tag,
        "panels": {},
    }
    first, second = {}, {}
    if panels and source["changeDX"] in ("descriptive", "usable"):
        original = read(bound(FROZEN / "receipt.json", SOURCE))
        short = ROOT / "TP65-inputs-a"
        src["sentences"] = confirmed(short)
        reference = read(
            DAY.parents[1] / "engine/validation/readers-tp66-short-2026-11.json"
        )
        if reference["inputReceiptPin"] != src["sentences"]:
            raise ValueError("Changed TP65 sentence roster")
        src["sentencePin"] = read(short / "receipt.json")["result"]["files"][
            "aligned.npz"
        ]
        with np.load(
            bound(short / "aligned.npz", src["sentencePin"]), allow_pickle=False
        ) as f:
            state = sentence_state(f["parents"], f["marks"][:, 0, 0], f["counts"])
            origin, native, word = f["source"], f["original"], f["word"]
        for panel, (x, tags, word_codes, marks) in panels.items():
            check()
            info = keys["source"]["panels"][panel]
            with np.load(
                saved(FROZEN, panel + "-profile-forecasts.npz", original),
                allow_pickle=False,
            ) as f:
                ids = f["ids"].astype(str)
            with np.load(
                bound(
                    DAY / "TP83-a" / (panel + "-raw.npz"),
                    raw["source"]["panels"][panel]["pin"],
                ),
                allow_pickle=False,
            ) as f:
                labels = f["word"]
            with np.load(
                bound(
                    DAY / "TP82-tag-inputs-resume-a" / (panel + "-keys.npz"),
                    info["inputPin"],
                ),
                allow_pickle=False,
            ) as f:
                if not (
                    np.array_equal(x, f["x"])
                    and np.array_equal(tags, f["tagHeads"])
                    and np.array_equal(word_codes, f["word"])
                    and np.array_equal(
                        word_codes, np.unique(labels, return_inverse=True)[1]
                    )
                ):
                    raise ValueError("Vector, word or reader order changed")
            selected = origin == panel
            states = align(
                ids, labels, native[selected], word[selected], state[selected]
            )
            if not np.array_equal(states == -2, labels == "no-emotion"):
                raise ValueError("Unexpected missing sentence roster")
            assigned = np.isin(labels, WORDS[panel])
            loss = marks[:, 1] == list(CHANGE).index("loss")
            if np.any(
                loss & ((marks[:, 0] < 0) | (marks[:, 0] >= list(NEEDS).index("none")))
            ):
                raise ValueError("A valid loss answer requires a named need")
            a, b = assigned & loss, (states == 1) & loss
            if int(assigned.sum()) != {"ed": 3153, "envent": 550}[panel]:
                raise ValueError("Assigned-word roster changed")
            dest = out / (panel + "-loss-rosters.npz")
            with dest.open("xb") as stream:
                np.savez_compressed(
                    stream,
                    assigned=assigned,
                    assignedLoss=a,
                    landedLoss=b,
                    sentence=states,
                    need=marks[:, 0],
                    change=marks[:, 1],
                )
            first[panel] = {
                "assigned": int(assigned.sum()),
                "assignedLoss": int(a.sum()),
                "landedLoss": int(b.sum()),
                "overlap": int((a & b).sum()),
            }
            aa = {
                i
                for i, (v, m) in enumerate(zip(labels, marks, strict=True))
                if v in WORDS[panel] and m[1] == 0
            }
            bb = {
                i
                for i, (v, m) in enumerate(zip(states, marks, strict=True))
                if v == 1 and m[1] == 0
            }
            second[panel] = {
                "assigned": sum(v in WORDS[panel] for v in labels),
                "assignedLoss": len(aa),
                "landedLoss": len(bb),
                "overlap": len(aa & bb),
            }
            src["panels"][panel] = {
                "artifact": pin(dest),
                "keyPin": info["inputPin"],
                "noSentencePanel": int((states == -2).sum()),
                "noValidSentenceAnswer": int((states == -1).sum()),
                "observedWithoutAlready": int((states == 0).sum()),
                "observedAlready": int((states == 1).sum()),
            }
    write(out / "input.json", src)
    for label, table in (("a", first), ("b", second)):
        write(out / f"build-{label}.json", table)
    return src, [first, second]
