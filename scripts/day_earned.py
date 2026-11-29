"""TP74 on chat. Bind the frozen forecasts to B's marks and the original DU reliability panel."""

from pathlib import Path

import numpy as np
from day_cpu import DAY
from day_keys_inputs import TP83
from day_land_ceilings import verified
from rapid_blend import estimate
from rapid_content import Q21, WEEK
from rapid_cpu_dispatch import confirmed
from rapid_head_check import bound, read
from rapid_marks import CHOICES
from rapid_pride_agency import align
from rapid_word_contrasts import draws, grouped_mean
from tompathy_engine.eval.readers.affect_data import ed_situations
from tompathy_engine.eval.readers.tp30 import CHANNELS
from tompathy_engine.eval.readers.tp39 import q6_features
from tompathy_engine.packs.trigger import FEATURES
from week_competence import PARTS
from word_table_lane import write


def inputs(check):
    gate_pin, receipt, gates = verified("DU-standing-inputs")
    folder = DAY / "TP83-a"
    if confirmed(folder) != TP83:
        raise ValueError("Different saved chat comparison")
    prior = read(folder / "receipt.json")["source"]
    with np.load(
        bound(folder / "ed-raw.npz", prior["panels"]["ed"]["pin"]), allow_pickle=False
    ) as z:
        words, writers, pride, standing_tags = (
            z[k] for k in ("word", "writer", "plain", "standingTags")
        )
    frame, intake = ed_situations(Path(".local/readers/data/empathetic-dialogues"))
    if (
        len(frame) != 24850
        or len(frame.writer.unique()) != 810
        or not np.array_equal(frame.label.to_numpy(str), words)
        or not np.array_equal(
            np.unique(frame.writer.to_numpy(str), return_inverse=True)[1], writers
        )
    ):
        raise ValueError("Source roster differs from the saved chat forecasts")
    src = receipt["source"]
    with np.load(
        bound(DAY / "DU-standing-inputs-a/aligned.npz", src["privateAlignmentPin"]),
        allow_pickle=False,
    ) as z:
        align(frame.id.to_numpy(str), z["ids"], z["persons"], writers)
        b = z["B"]
    if src["fields"] != list(CHOICES):
        raise ValueError("Different order of standing fields")
    transfer = read(WEEK / "Q21-transfer.json")
    if not transfer["nativeExited"] or not transfer["priorFlockReleased"]:
        raise ValueError("Unverified Q21 release")
    mirror = Path(transfer["mirror"])
    q = read(bound(mirror / "receipt.json", Q21))
    qscore = q["outputs"]["ed-ten.npz"]
    with np.load(bound(mirror / "ed-ten.npz", qscore), allow_pickle=False) as z:
        ten = z["ten"]
    if (
        ten.shape != (len(words), 10)
        or not np.array_equal(ten[:, -1], pride)
        or standing_tags.shape != (len(words), 6)
    ):
        raise ValueError("Saved channel or tag roster differs")
    features, q6 = q6_features(frame, Path(".local/word-table"), check)
    if q6 != prior["sourcePins"]["Q6"] or Q21 != prior["sourcePins"]["Q21"]:
        raise ValueError("Stand-in features or saved channels differ")
    parts = features[:, [FEATURES.index(k) for k in PARTS]]
    complete = np.isfinite(parts).all(1)
    sd = parts[complete].std(0)
    if (
        not np.all(sd > 0)
        or not np.isfinite(standing_tags).all()
        or not np.isfinite(ten).all()
    ):
        raise ValueError("Undefined source forecast or scale")
    readings = {
        "pride": pride,
        "standingTags": standing_tags,
        "competenceParts": parts,
        "shame": ten[:, CHANNELS.index("SHAME")],
    }
    cw = {field: gates[field]["CW"] for field in CHOICES}
    source = {
        "panel": "ed",
        "reports": len(frame),
        "writers": 810,
        "draws": 2000,
        "intakePin": intake["intakePin"],
        "originalAlignment": TP83,
        "Q21": Q21,
        "Q21ChatScores": qscore,
        "Q6": q6,
        "standingReceipt": gate_pin,
        "privateAlignmentPin": src["privateAlignmentPin"],
        "originalForecasts": prior["panels"]["ed"]["pin"],
        "readerReceipts": src["readerReceipts"],
        "fieldUsability": cw,
        "validCompetence": int(complete.sum()),
    }
    return source, (words, writers, b, readings, cw)


def compare(words, writers, marks, readings, cw, check):
    parts = readings["competenceParts"]
    ok = np.isfinite(parts).all(1)
    competence = np.full(len(words), np.nan)
    competence[ok] = ((parts[ok] - parts[ok].mean(0)) / parts[ok].std(0)).mean(1)
    # TP83 orders these six columns status, approval, competition, honor, acceptance, power.
    outcomes = {
        "PRIDE": readings["pride"],
        "Respect": readings["standingTags"][:, :4].mean(1),
        "Competence": competence,
        "SHAME": readings["shame"],
    }
    who, standing, known, earned = marks.T
    rose = standing == 0
    fall = standing == 1
    unearned = rose & (earned == 1)
    own = fall & (who == 0)
    controls = [
        (
            "earned-minus-unearned",
            rose & (earned == 0),
            unearned,
            ("standing", "earned"),
        ),
        (
            "unearned-minus-no-rise",
            unearned,
            np.isin(standing, [1, 2]),
            ("standing", "earned"),
        ),
        (
            "own-minus-others-fall",
            own,
            fall & np.isin(who, [1, 2]),
            ("standing", "whose"),
        ),
        (
            "seen-minus-unseen-fall",
            fall & (known == 0),
            fall & (known == 1),
            ("standing", "known"),
        ),
    ]
    result = {}
    for word in ["all", *np.unique(words)]:
        within = np.ones(len(words), bool) if word == "all" else words == word
        result[word] = {}
        for i, (label, left, right, fields) in enumerate(controls):
            gate = min(
                (cw[f] for f in fields), key=["not used", "weak", "usable"].index
            )
            rows = {}
            result[word][label] = {"CW": gate, "outcomes": rows}
            for name in ("PRIDE", "Respect", "Competence") if i < 2 else ("SHAME",):
                check()
                values = outcomes[name]
                a = within & left & np.isfinite(values)
                b = within & right & np.isfinite(values)
                people = np.unique(writers[a | b])
                row = {
                    "left": int(a.sum()),
                    "right": int(b.sum()),
                    "writers": len(people),
                }
                rows[name] = row
                if gate == "not used" or min(row["left"], row["right"]) < (
                    1 if word == "all" else 50
                ):
                    continue
                weight = draws(len(people)) if len(people) > 1 else np.ones((1, 1))
                aa = grouped_mean(values, writers, a, people, weight)
                bb = grouped_mean(values, writers, b, people, weight)
                row.update(
                    leftMean=estimate(aa),
                    rightMean=estimate(bb),
                    difference=estimate(aa - bb),
                )
    return result


def run(out, check):
    from day_earned_check import compare as independent

    source, data = inputs(check)
    write(out / "input.json", source)
    builds = []
    for k, fn in (("a", compare), ("b", independent)):
        result = fn(*data, check)
        write(out / f"build-{k}.json", result)
        builds.append(result)
    return source, builds
