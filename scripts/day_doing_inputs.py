"""Bind the two TP83 panels to saved original forecasts, head weights and writer rosters."""

import csv
from pathlib import Path

import numpy as np
import pandas as pd
from rapid_content import PRIDE, Q21, WEEK
from rapid_cpu_dispatch import ROOT, confirmed
from rapid_head_check import HEAD, bound, pin, read
from rapid_inputs import key
from rapid_marks import CHOICES
from rapid_outside import GENERATION
from rapid_standing_agreement import authors, marks
from rapid_standing_return import REG
from scipy.special import expit
from tompathy_engine.eval.readers.affect_data import ed_situations
from tompathy_engine.eval.readers.tp36 import verify_order
from tompathy_engine.eval.readers.tp39 import TP28, saved
from tompathy_engine.packs.trigger import TAGS
from week_pride_inputs import FROZEN, SOURCE

HANDOFF = "88fcca4a29fe0612069caff1403f27d309d71d77c4b7d488f2cdce55280a2b90"
STANDING = ("status", "approval", "competition", "honor", "belonging", "power")


def prepare(out, check):
    original = read(bound(FROZEN / "receipt.json", SOURCE))
    cfg = read(bound(ROOT / "registration.json", REG))
    roster = read(bound(ROOT / "inputs/inputs.json", cfg["inputManifest"]))
    binding = read(
        bound(ROOT.parent / "day-20261128/standing-chat-handoff.json", HANDOFF)
    )
    ids, people, _, _ = authors(roster)
    lookup = {ident: i for i, ident in enumerate(ids)}
    answers, prompt_pin = marks(binding["B"], "B", cfg, ids, check)
    standing = answers[:, list(CHOICES).index("standing")]
    rose = np.where(standing < 0, np.nan, standing == CHOICES["standing"].index("rose"))
    check()
    model_dir = WEEK / "TP58-candidate-b/payload/models"
    with np.load(bound(model_dir / "tags.npz", HEAD), allow_pickle=False) as h:
        tag_weights, tag_bias = h["weights"].astype(float), h["bias"].astype(float)
    with np.load(bound(model_dir / "pride.npz", PRIDE), allow_pickle=False) as h:
        pride = h["theta"].astype(float).ravel()
    if tag_weights.shape != (19, 384) or pride.shape != (385,):
        raise ValueError("Registered tag or PRIDE dimensions differ")
    q = read(WEEK / "Q21-transfer.json")
    if not q["nativeExited"] or not q["priorFlockReleased"]:
        raise ValueError("Q21 native release missing")
    mirror = Path(q["mirror"])
    score_receipt = read(bound(mirror / "receipt.json", Q21))
    tp28 = Path(".local/nine-channel/tp28-a")
    tags_receipt = read(bound(tp28 / "receipt.json", TP28))
    if list(tags_receipt["protocol"]["tags"]) != list(TAGS):
        raise ValueError("Original tag order differs")
    bridge = ROOT / "TP69-a"
    bridge_pin = confirmed(bridge)
    bridge_result = read(bridge / "receipt.json")["result"]
    sources = {}
    for name, count in (("envent", 6600), ("ed", 24850)):
        check()
        with np.load(
            saved(FROZEN, name + "-profile-forecasts.npz", original), allow_pickle=False
        ) as f:
            native = f["ids"].astype(str)
        if len(native) != count or len(set(native)) != count:
            raise ValueError("Forecast census differs")
        with np.load(saved(FROZEN, "vectors.npz", original), allow_pickle=False) as f:
            vectors = f[name]
        f_tags = saved(tp28, name + "/scores.npz", tags_receipt)
        verify_order(f_tags, native)
        with np.load(f_tags, allow_pickle=False) as f:
            tags = f["scores"].astype(float)
        ten = name + "-ten.npz"
        with np.load(
            bound(mirror / ten, score_receipt["outputs"][ten]), allow_pickle=False
        ) as f:
            plain = f["ten"][:, -1].astype(float)
        check()
        if not np.allclose(
            expit(vectors @ tag_weights.T + tag_bias), tags, rtol=0, atol=1e-5
        ) or not np.allclose(
            expit(vectors @ pride[:-1] + pride[-1]), plain, rtol=0, atol=1e-5
        ):
            raise ValueError(
                "Head calculations differ from the saved per-report forecasts"
            )
        selected = [lookup[key(name, ident)] for ident in native]
        if name == "envent":
            frame = (
                pd.read_csv(
                    bound(GENERATION, roster["generationPin"]),
                    sep="\t",
                    quoting=csv.QUOTE_NONE,
                    dtype=str,
                    keep_default_na=False,
                    usecols=["text_id", "prolific_id", "emotion", "self_responsblt"],
                )
                .set_index("text_id", verify_integrity=True)
                .loc[native]
            )
            writer, word = frame.prolific_id.to_numpy(str), frame.emotion.to_numpy(str)
            own = pd.to_numeric(
                frame.self_responsblt.replace({"": np.nan, "NA": np.nan}),
                errors="raise",
            ).to_numpy(float)
            with np.load(
                saved(FROZEN, "envent-targets.npz", original), allow_pickle=False
            ) as f:
                if not np.array_equal(f["ids"].astype(str), native):
                    raise ValueError("Event fit flags are out of order")
                fitted = f["train"].astype(bool)
            if fitted.sum() != 1199 or len(set(writer)) != 2379:
                raise ValueError("Training membership or event writer count differs")
        else:
            frame, identity = ed_situations(
                Path(".local/readers/data/empathetic-dialogues")
            )
            if identity["intakePin"] != roster["edIntakePin"] or not np.array_equal(
                frame.id, native
            ):
                raise ValueError("Chat row order or intake differs")
            writer, word = frame.writer.to_numpy(str), frame.label.to_numpy(str)
            with np.load(
                bound(
                    bridge / "pride-responsibility.npz", bridge_result["futureJoinPin"]
                ),
                allow_pickle=False,
            ) as f:
                if not (
                    np.array_equal(f["word"], word)
                    and np.array_equal(f["pride"], plain)
                    and np.array_equal(
                        f["writer"], np.unique(writer, return_inverse=True)[1]
                    )
                ):
                    raise ValueError(
                        "Chat responsibility and original forecasts differ"
                    )
                own = f["own"].astype(float)
            fitted = np.zeros(count, dtype=bool)
        if not np.array_equal(people[selected], [name + ":" + w for w in writer]):
            raise ValueError("Q27 writer alignment differs")
        if not (np.isin(own, np.arange(1, 6)) | np.isnan(own)).all():
            raise ValueError("Own responsibility outside 1–5")
        file = out / (name + "-raw.npz")
        with file.open("xb") as f:
            np.savez_compressed(
                f,
                x=vectors,
                tagWeights=tag_weights,
                prideWeight=pride[:-1],
                plain=plain,
                standingTags=tags[:, [TAGS.index(k) for k in STANDING]],
                rose=rose[selected],
                own=own,
                fitted=fitted,
                word=word,
                writer=np.unique(writer, return_inverse=True)[1],
                draws=np.random.default_rng(23).integers(
                    0, len(set(writer)), size=(2000, len(set(writer))), dtype=np.uint16
                ),
            )
        sources[name] = {
            "pin": pin(file),
            "reports": count,
            "writers": len(set(writer)),
            "ownValid": int(np.isfinite(own).sum()),
            "standingValid": int(np.isfinite(rose[selected]).sum()),
            "fitReports": int(fitted.sum()),
        }
    return {
        "panels": sources,
        "sourcePins": {
            "original": SOURCE,
            "TP69": bridge_pin,
            "TP28": TP28,
            "Q21": Q21,
            "Q27": binding["B"]["sourceReceiptPin"],
            "standingProtocol": prompt_pin,
            "Q6": bridge_result["sourcePins"]["Q6"],
            "prideWeights": PRIDE,
            "tagWeights": HEAD,
        },
    }
