"""Join the public forum and talk-page ratings to their saved topic and tag inputs."""

import numpy as np
import week_spark as fit
import word_table_lane as lane
from rapid_gpu import require_pin
from scipy.special import expit
from tompathy_engine.packs.trigger import TAGS
from w39_standing_inputs import Q33_RECEIPT


def source(week, slug, proof, check):
    path = fit.MODELS / "tags.npz"
    require_pin(path, lane.read(fit.ROOT / "registration.json")["models"]["tags.npz"])
    with np.load(path, allow_pickle=False) as d:
        weights, bias = d["weights"], d["bias"]
    if slug == "forum":
        from w39_week41_relative import bind

        file, _ = bind(week, check)
        with np.load(week / "cards/TP137-intake/rows.npz", allow_pickle=False) as d:
            people = d["author"]
        selected = np.bincount(people)[people] >= 5
        with np.load(file, allow_pickle=False) as d:
            x, tx, target = (d[k][selected] for k in ("x", "tag_x", "award"))
            anchor = d["curiosity"][selected]
        logits = tx @ weights.T + bias
        if not np.allclose(
            expit(logits[:, TAGS.index("curiosity")]), anchor, atol=1e-6
        ):
            raise ValueError("Tag head disagrees with the original forum forecasts")
    else:
        observed = week / "copies/TP108"
        meta = lane.read(observed / "inputs.json")
        require_pin(observed / "observed.npz", meta["arrayPin"])
        original = week.parent / "day-20261128/archive-b/jobs/Q33"
        require_pin(original / "receipt.json", Q33_RECEIPT)
        tag_job = week / "jobs/Q61"
        tag_receipt = lane.read(tag_job / "done.json")
        if (
            meta["sourceReceiptPin"] != Q33_RECEIPT
            or tag_receipt["sourceReceiptPin"] != Q33_RECEIPT
            or not tag_receipt["originalTagsReproduced"]
        ):
            raise ValueError("Talk and tag inputs differ from the original messages")
        with np.load(observed / "observed.npz", allow_pickle=False) as d:
            people, flags, anchor = (d[k] for k in ("speaker", "admin", "tags"))
        counts = np.bincount(people)
        positives = np.bincount(people, weights=flags)
        selected = ((counts >= 20) & ((positives == 0) | (positives == counts)))[people]
        target = flags[selected]
        x = np.empty((int(selected.sum()), 384), np.float32)
        tx = np.empty_like(x)
        cursor = dest = 0
        for key, stamp in sorted(
            lane.read(original / "receipt.json")["artifacts"].items()
        ):
            if not key.startswith("frozen/from-") or not key.endswith(".npz"):
                continue
            check()
            file = original / key
            require_pin(file, stamp)
            if file.name != f"from-{cursor:06}.npz":
                raise ValueError("Discontinuous talk-page batches")
            tag_file = tag_job / "batches" / file.name
            require_pin(tag_file, tag_receipt["batches"][file.name])
            with (
                np.load(file, allow_pickle=False) as base,
                np.load(tag_file, allow_pickle=False) as tags,
            ):
                end = cursor + len(base["id"])
                take = selected[cursor:end]
                stop = dest + int(take.sum())
                if not np.array_equal(base["id"], tags["id"]) or not np.array_equal(
                    base["tags"], anchor[cursor:end]
                ):
                    raise ValueError(
                        "Talk-page vectors and original forecasts lost alignment"
                    )
                x[dest:stop], tx[dest:stop] = base["x"][take], tags["needX"][take]
                cursor, dest = end, stop
        if cursor != len(people) or dest != len(x):
            raise ValueError("Incomplete talk-page inputs")
        logits = tx @ weights.T + bias
        if not np.allclose(expit(logits), anchor[selected], atol=1e-5, rtol=0):
            raise ValueError("Talk-page tag scores differ from the saved forecasts")
    who = np.unique(people[selected], return_inverse=True)[1]
    counts = np.bincount(who)
    hist = {str(k): int(n) for k, n in enumerate(np.bincount(counts)) if n}
    if (
        hist != proof["observedTextsPerPersonHistogram"]
        or len(who) != proof["observedTexts"]
    ):
        raise ValueError("Selected roster differs from the source-shaped simulation")
    scores = np.bincount(who, weights=target) / counts
    return (
        {"x": x, "needX": tx, "tagLogits": logits, "tags": expit(logits)},
        who,
        scores[who, None],
    )
