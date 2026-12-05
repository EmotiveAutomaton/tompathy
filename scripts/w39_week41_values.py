"""TP145 topic-matched contrasts, using the original writer ratings and fixed value dictionary."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_cards import event_inputs
from w39_event import RATINGS


def measure(week, check):
    import op_cell_contrast as op
    from op_topics import _kmeans

    test = lane.read(week / "week41/selftests/cell_contrast.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("Cell-contrast operator failed its selftest")
    parent = week / "cards/TP145-list/result.json"
    census = lane.read(parent)
    path = parent.parent / "word-flags.npz"
    require_pin(path, census["privateFlagPin"])
    events, saved, _ = event_inputs(week)
    with np.load(path, allow_pickle=False) as z:
        if not np.array_equal(z["id"], events["id"]):
            raise ValueError("Value flags and independently rated events differ")
        flag = z["flag"]
    if flag.dtype != bool or int(flag.sum()) != census["textsNamingAValue"]:
        raise ValueError("Value-word count differs")
    check()
    _, topic, _ = _kmeans(saved["x"], 32, np.random.default_rng(41), 300)
    emotion = events["emotion"]
    emotion_code = np.unique(emotion, return_inverse=True)[1]
    strata = topic * (int(emotion_code.max()) + 1) + emotion_code
    y = events["Y"]
    own = y[:, RATINGS.index("self_responsblt")]
    anger = emotion == "anger"
    if not {"anger", "shame", "guilt"} <= set(emotion):
        raise ValueError("Original emotion coding differs")
    directed = (np.isin(emotion, ("shame", "guilt")) | (anger & (own >= 4))).astype(
        float
    )
    directed[anger & ~np.isfinite(own)] = np.nan
    tables = {}
    for field, scores, groups in (
        ("self_directed", directed, topic),
        ("own_control", y[:, RATINGS.index("self_control")], strata),
        ("standards_clash", y[:, RATINGS.index("standards")], strata),
    ):
        cells = [np.flatnonzero(groups == g) for g in np.unique(groups)]
        shuffle_dir = week / "cards/TP145-contrasts" / field
        shuffle_dir.mkdir(exist_ok=True)
        estimates, passes, void = [], 0, 0
        for i in range(200):
            check()
            f = shuffle_dir / f"{i:03}.json"
            if not f.exists():
                rng = np.random.default_rng([41, i])
                copy = flag.copy()
                for cell in cells:
                    copy[cell] = rng.permutation(flag[cell])
                result = op.run(scores, copy, ~copy, groups, events["writer"], seed=41)
                lane.write(
                    f,
                    {
                        "source": census["privateFlagPin"],
                        "operator": test["sha256"],
                        "draw": i,
                        "estimate": result["strat"],
                        "higher": op.verdict(result, "higher")["word"],
                    },
                )
            draw = lane.read(f)
            if (draw["source"], draw["operator"], draw["draw"]) != (
                census["privateFlagPin"],
                test["sha256"],
                i,
            ):
                raise ValueError("Different value-word shuffle source")
            if draw["estimate"] is not None:
                estimates.append(draw["estimate"])
            passes += draw["higher"] == "met"
            void += draw["higher"] == "void"
        margin = (
            2.8 * float(np.std(estimates, ddof=1)) if len(estimates) == 200 else None
        )
        real = op.run(scores, flag, ~flag, groups, events["writer"], seed=41)
        higher = op.verdict(real, "higher")["word"]
        below = op.verdict(real, "no_higher", m=margin)["word"]
        if real["void"] or passes > 20 or margin is None:
            verdict = "void"
        elif higher == "met":
            verdict = "met"
        elif below == "met":
            verdict = "missed"
        else:
            verdict = "undecided"
        tables[field] = {
            "real": real,
            "margin": margin,
            "shufflePasses": passes,
            "shuffledVoid": void,
            "finiteShuffledEstimates": len(estimates),
            "shuffles": 200,
            "verdict": verdict,
        }
    return {
        "people": census["people"],
        "texts": len(flag),
        "listReceiptPin": lane.pin(parent),
        "operatorPin": test["sha256"],
        "tables": tables,
        "listCheckPassed": tables["standards_clash"]["verdict"] == "met",
        "limit": "Recalled accounts cannot identify whether naming a value preceded the feeling. The card is void when the standards-clash dictionary check does not pass.",
    }
