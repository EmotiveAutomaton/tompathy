"""Repeat TP34's registered word lifts with writer-held-out length and pleasantness adjustment."""

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_inputs import key
from tompathy_engine.eval.readers.affect_data import ed_situations
from tompathy_engine.eval.readers.tp34 import NAMES, permutation_reference, writer_lifts
from w39_week42_lead import answer_panel
from w39_week42_need_auc import clear
from w39_week42_parent_pairs import signed

PARENT = "9550252826580d6d11be3bbd14a88db0f6fbed902d49beebcadaaa122abd3d61"


def measure(week, check):
    parent = week.parents[1] / "engine/validation/readers-word-recipes-2026-11.json"
    require_pin(parent, PARENT)
    original = lane.read(parent)
    folder = week.parent / "nine-channel/tp30-frozen-a"
    require_pin(folder / "receipt.json", original["sourceReceiptPinFrozen"])
    frame, identity = ed_situations(week.parent / "readers/data/empathetic-dialogues")
    if identity != lane.read(folder / "receipt.json")["sources"]["ed"]:
        raise ValueError("Chat intake differs from the original word table")
    forecasts = folder / "ed-profile-forecasts.npz"
    require_pin(forecasts, original["sources"]["arrays"][forecasts.name])
    with np.load(forecasts, allow_pickle=False) as arr:
        if not np.array_equal(frame.id, arr["ids"]):
            raise ValueError("Word and forecast orders differ")
        scores = arr["probabilities"].astype(float)
    answers, pins = answer_panel(week, "G55", len(frame))
    if list(answers) != [key("ed", item) for item in frame.id]:
        raise ValueError("G55 and word table orders differ")
    control = np.column_stack((np.log1p(frame.text.str.split().str.len()),
                               signed(np.asarray(list(answers.values()), dtype=float))))
    labels, people = frame.label.to_numpy(), frame.writer.to_numpy(dtype=str)
    words, before, bands, counts = writer_lifts(scores, labels, people, check)
    for i, name in enumerate(words):
        ref = original["rows"][name]
        for measured, field in ((before[i], "lifts"), (bands[0, i], "low"), (bands[1, i], "high"),
                                (counts[i], "finiteDraws")):
            if not np.allclose(measured, ref[field], atol=1e-8, rtol=0):
                raise ValueError("Original word lifts or writer intervals differ")
    adjusted = clear(scores, control, people)
    _, point, ci, valid = writer_lifts(adjusted, labels, people, check)
    if not np.isfinite(point).all() or not np.isfinite(ci).all():
        raise ValueError("Undefined adjusted word lift")
    result = {word: dict(n=int(np.sum(labels == word)), estimate=point[i].tolist(),
                         lo=ci[0, i].tolist(), hi=ci[1, i].tolist(), draws=valid[i].tolist())
              for i, word in enumerate(words)}
    return {"parentPin": PARENT, "G55": pins, "channels": NAMES, "words": result,
            "topTwo": permutation_reference(words, point, 2), "topThree": permutation_reference(words, point, 3),
            "texts": len(frame), "writers": len(set(people)),
            "limit": "Each word is an assigned situation label. Residuals have no probability-scale quiet threshold."}
