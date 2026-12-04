"""TP125(b). Compare the prespecified chat labels on the saved tag and named-loss readings."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from w39_anxiety_loss import agreed, named, standardized
from w39_carry import load
from w39_leg40 import write

MOVED = ("grateful", "sentimental")
SAD = ("sad", "devastated")
# The ED inventory includes several open-valence labels, including surprised and anticipating.
OTHER_POSITIVE = (
    "caring",
    "confident",
    "content",
    "excited",
    "faithful",
    "hopeful",
    "impressed",
    "joyful",
    "proud",
    "trusting",
)


def measure(week, name, check):
    root, source = load(week)
    names = source["TP84"]["outcomes"]["panels"]["ed"]["words"]
    ids = np.load(root / "ed-ids.npy", allow_pickle=False)
    with np.load(root / "ed-mark.npz", allow_pickle=False) as data:
        words = np.array(names)[data["word"]]
        writer = data["writer"]
    counts = {
        label: int((words == label).sum()) for label in (*MOVED, *SAD, *OTHER_POSITIVE)
    }
    if len(words) != 24850 or len(np.unique(writer)) != 810 or min(counts.values()) < 1:
        raise ValueError("Chat roster or emotion inventory differs")
    out = {
        "card": name,
        "labelCounts": counts,
        "texts": len(words),
        "writers": len(np.unique(writer)),
        "target": list(MOVED),
        "otherPositive": list(OTHER_POSITIVE),
        "sad": list(SAD),
        "descriptive": True,
        "carryPin": lane.pin(root / "manifest.json"),
    }
    if name == "TP125-chat-loss":
        votes = agreed(
            named(week, "ed", "Q42", "B", ids), named(week, "ed", "G19", "W", ids)
        )
        out["tables"] = {}
        for label, selection in (
            ("gratefulOrSentimental", np.isin(words, MOVED)),
            ("sadOrDevastated", np.isin(words, SAD)),
        ):
            denom = int((selection & (votes >= 0)).sum())
            num = int((selection & (votes == 1)).sum())
            out["tables"][label] = {
                "available": int(selection.sum()),
                "agreed": denom,
                "named": num,
                "share": num / denom if denom else None,
                "excluded": int(selection.sum()) - denom,
            }
        out["sourceReceipts"] = {
            job: lane.pin(week / "jobs" / job / "ed/done.json")
            for job in ("Q42", "G19")
        }
    elif name == "TP125-chat-acceptance":
        import op_cell_contrast as op
        from rapid_head_check import HEAD
        from rapid_inputs import key
        from scipy.special import expit
        from tompathy_engine.eval.readers.tp36 import verify_order
        from tompathy_engine.eval.readers.tp39 import TP28, saved
        from tompathy_engine.packs.trigger import TAG_MAP_V2, TAGS
        from week_pride_inputs import SOURCE

        original = week.parent / "nine-channel/tp28-a"
        require_pin(original / "receipt.json", TP28)
        scorefile = saved(
            original, "ed/scores.npz", lane.read(original / "receipt.json")
        )
        forecasts = week.parent / "nine-channel/tp30-frozen-a"
        require_pin(forecasts / "receipt.json", SOURCE)
        roster = saved(
            forecasts, "ed-profile-forecasts.npz", lane.read(forecasts / "receipt.json")
        )
        with np.load(roster, allow_pickle=False) as d:
            verify_order(scorefile, d["ids"])
            if not np.array_equal(ids, [key("ed", k) for k in d["ids"].astype(str)]):
                raise ValueError("Saved chat scores and ordered IDs differ")
        head = week.parent / "week-20261122/TP58-candidate-b/payload/models/tags.npz"
        require_pin(head, HEAD)
        with (
            np.load(root / "ed-mark.npz", allow_pickle=False) as data,
            np.load(head, allow_pickle=False) as h,
        ):
            x, weights, bias = data["x"], h["weights"], h["bias"]
            if not np.array_equal(data["tags"], weights):
                raise ValueError(
                    "Carried tag head differs from the qualified original head"
                )
        with np.load(scorefile, allow_pickle=False) as d:
            linear = x @ weights.T + bias
            gap = float(np.max(np.abs(expit(linear) - d["scores"])))
            if linear.shape != (24850, 19) or not np.isfinite(gap) or gap > 1e-5:
                raise ValueError(
                    "Tag encoder does not reproduce all 19 saved probabilities"
                )
        ix = np.array([TAG_MAP_V2.get(t) == "N3" for t in TAGS])
        y = standardized(standardized(linear[:, ix]).mean(1))
        rot = []
        for j in range(200):
            if j % 10 == 0:
                check()
            values = x @ heads(weights[ix], "TP125", "rot", j).T
            rot.append(standardized(standardized(values).mean(1)))
        result = op.run(
            y,
            np.isin(words, MOVED),
            np.isin(words, OTHER_POSITIVE),
            np.zeros(len(x)),
            writer,
            y_rot=rot,
            B=2000,
            seed=23,
        )
        out.update(
            result=result,
            call=op.verdict(result, "higher")["word"],
            maxTagError=gap,
            tagHeadPin=HEAD,
            sourceReceiptPin=TP28,
            scorePin=lane.pin(scorefile),
            operatorPin=lane.pin(Path(op.__file__)),
        )
    else:
        raise ValueError("Unknown TP125 comparison")
    check()
    write(week / "cards" / name / "result.json", out)
    return 0
