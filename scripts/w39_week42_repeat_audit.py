"""TP181. Revisit the retained TP39 writer halves with matched chat controls."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_inputs import key
from tompathy_engine.eval.readers import person_halves as halves
from tompathy_engine.eval.readers.affect_data import ed_situations
from tompathy_engine.eval.readers.tp39 import TAGS, TP28, saved, verify_order
from w39_week42_chat_audits import controls
from w39_week42_need_auc import clear
from w39_week42_parent_pairs import signed
from w39_week42_q83_pairs import paired_source
from w39_week42_second import paired_controls
from w39_week42_topup_lag import operator

PARENT = "6fc289d9737b3f44836fe65a91a08c77cbe78f56007f6c45db44423ad86db007"


def panels(week, frame, plain):
    ids, first, second, refs = paired_source(week, "G55")
    if ids != [key("ed", i) for i in frame.id] or not np.array_equal(
        signed(first), plain[:, 1]
    ):
        raise ValueError("The original G55 panel differs")
    ratings, agreement, rel = paired_controls(first, second, frame.writer.to_numpy(str))
    if agreement["texts"] != 24850 or agreement["writers"] != 810:
        raise ValueError("Incomplete chat controls")
    arms = {
        "W": plain,
        **{k: np.column_stack((plain[:, 0], v)) for k, v in ratings.items()},
    }
    return arms, agreement, rel, refs


def review(stats):
    if stats["interval"] is None or stats["value"] is None:
        return "could not say"
    if stats["value"] >= 0.15 and stats["interval"][0] > 0:
        return "kept"
    return "gone" if stats["interval"][1] < 0.15 else "could not say"


def word_split(people, words, names):
    from rapid_content import order

    labels = sorted(set(words), key=lambda s: order("TP62:word:23:", s))
    if len(labels) != 32:
        raise ValueError("Different set of assigned words")
    first = set(labels[:16])
    half = np.asarray([int(w not in first) for w in words])
    both = set(people[half == 0]) & set(people[half == 1])
    keep = [k for k in names if k in both]
    index = {k: i for i, k in enumerate(keep)}
    owner = np.asarray([index.get(k, -1) for k in people])
    half[owner < 0] = -1
    return keep, owner, half


def measure(week, check, *, disjoint=False):
    parent = week.parents[1] / "engine/validation/readers-writer-halves-2026-11.json"
    require_pin(parent, PARENT)
    original = lane.read(parent)["estimate"]
    df, intake = ed_situations(week.parent / "readers/data/empathetic-dialogues")
    ids, people, words = [df[k].to_numpy(str) for k in ("id", "writer", "label")]
    names, who, half = halves.split(people, ids)
    if (len(names), int(sum(who >= 0))) != (
        original["eligibleWriters"],
        original["eligibleTexts"],
    ):
        raise ValueError("Writer split differs")
    folder = week.parent / "nine-channel/tp28-a"
    require_pin(folder / "receipt.json", TP28)
    info = lane.read(folder / "receipt.json")
    if info["sources"]["ed"]["identity"] != intake or info["protocol"]["tags"] != list(
        TAGS
    ):
        raise ValueError("Incompatible tag panel")
    path = saved(folder, "ed/scores.npz", info)
    verify_order(path, ids)
    with np.load(path, allow_pickle=False) as f:
        tags = f["scores"].astype(float)
    if tags.shape != (24850, 19) or not np.isfinite(tags).all():
        raise ValueError("Missing original forecast")
    arms, agreement, _, refs = panels(week, df, controls(week, df)[0])
    extra = {}
    if disjoint:
        source = week / "cards/TP181-TP39/result.json"
        require_pin(
            source, "ea51449433be48ddd87423c63d11eff8d113b64a9be48cf78cc4d137dac3ca5b"
        )
        first = lane.read(source)
        if (
            first["answerPins"] != refs
            or first["tagsPin"] != lane.pin(path)
            or first["parentPin"] != PARENT
            or first["writers"] != len(names)
            or first["replay"]["value"] != original["sets"]["tags"]["value"]
        ):
            raise ValueError("Unmatched original profiles")
        names, who, half = word_split(people, words, names)
        extra = {
            "originalAudit": lane.pin(source),
            "excludedWriters": first["writers"] - len(names),
            "textsByHalf": [int(sum(half == k)) for k in (0, 1)],
        }
    draws = halves.resamples(len(names))

    def profile(matrix):
        return halves.half_departures(matrix, words, people, who, half)

    def stability(z):
        _, group = halves.stability(
            z, ["tags/" + k for k in TAGS], {"tags": list(range(19))}, draws, check
        )
        return {k: group["tags"][k] for k in ("value", "interval", "validDraws")}

    profiles = profile(tags)
    replay = stability(profiles)
    prior = original["sets"]["tags"]
    if not disjoint and not np.allclose(
        [replay["value"], *replay["interval"]],
        [prior["value"], *prior["interval"]],
        atol=1e-10,
        rtol=0,
    ):
        raise ValueError("The split-half statistic differs")
    op = operator(week)
    estimates = {}
    for role, matrix in arms.items():
        check()
        if disjoint:
            side = week / "cards/TP181-TP39-disjoint" / (role + ".json")
            binding = {"role": role, "operator": lane.pin(Path(op.__file__)), **extra}
            if side.is_file():
                stored = lane.read(side)
                if stored["binding"] != binding:
                    raise ValueError("Different disjoint prompt checkpoint")
                estimates[role] = stored["result"]
                continue
        pair = profile(matrix)
        adjusted = np.stack(
            [clear(profiles[i], pair[i], np.array(names)) for i in (0, 1)]
        )
        stats = stability(adjusted)
        score = op.run(
            profiles[1],
            None,
            pair[0],
            reading_pred=profiles[0],
            group=np.arange(len(names)),
            n_folds=5,
            B=2000,
            n_shuffle=200,
            seed=0,
            score_names=["acceptance" if k == "belonging" else k for k in TAGS],
        )
        estimates[role] = {
            "stability": stats,
            "call": review(stats),
            "prediction": score,
        }
        if disjoint:
            lane.write(side, {"binding": binding, "result": estimates[role]})
    return {
        "unit": "TP181-TP39-disjoint" if disjoint else "TP181-TP39",
        **extra,
        "parentPin": PARENT,
        "tagsPin": lane.pin(path),
        "answerPins": refs,
        "agreement": agreement,
        "replay": replay,
        "panels": estimates,
        "writers": len(names),
        "texts": int(sum(who >= 0)),
        "operatorPin": lane.pin(Path(op.__file__)),
        "limit": "Within-file split. The separate identification result stays unchanged.",
    }
