"""TP67's direct three-level split using the complete chat portion of the original G12 prefix."""

import numpy as np
from day_cpu import DAY
from day_land_ceilings import verified
from day_standing_prefix_check import direct
from rapid_cpu_dispatch import ROOT, confirmed
from rapid_head_check import bound, pin, read
from rapid_marks import CHOICES
from rapid_pride_agency import WORDS, align, compare
from tompathy_engine.eval.readers.tp39 import saved
from week_pride_inputs import FROZEN, SOURCE
from word_table_lane import write


def run(out, check):
    h, rec, tables = verified("DU-standing-inputs")
    source = rec["source"]
    panel = DAY / "DU-standing-inputs-a"
    gate = tables["whose"]
    bridge = ROOT / "TP69-a"
    original = ROOT / "TP67-original-a"
    bridge_pin, original_pin = confirmed(bridge), confirmed(original)
    prior = read(original / "receipt.json")["result"]
    if prior["sourceReceiptPin"] != bridge_pin or gate["levels"] != CHOICES["whose"]:
        raise ValueError("Earlier agency comparison or original input differs")
    forecast = read(bridge / "receipt.json")["result"]["futureJoinPin"]
    ordered = saved(
        FROZEN, "ed-profile-forecasts.npz", read(bound(FROZEN / "receipt.json", SOURCE))
    )
    with np.load(
        bound(bridge / "pride-responsibility.npz", forecast), allow_pickle=False
    ) as z:
        x, y, w = (z[k] for k in ("pride", "word", "writer"))
    with (
        np.load(ordered, allow_pickle=False) as z,
        np.load(
            bound(panel / "aligned.npz", source["privateAlignmentPin"]),
            allow_pickle=False,
        ) as m,
    ):
        if not np.all(m["sources"] == "ed") or len(x) != 24850 or y.shape != w.shape:
            raise ValueError("Wrong original chat roster")
        align(z["ids"].astype(str), m["ids"], m["persons"], w)
        mark = m["B"][:, source["fields"].index("whose")]
    if gate["jointlyValid"] + gate["BOnly"] != int((mark >= 0).sum()) or any(
        prior["reports"][word]["total"] != count or np.count_nonzero(y == word) != count
        for word, count in WORDS.items()
    ):
        raise ValueError("Chat word census or agency response census differs")
    inputs = {
        "readerReceipts": source["readerReceipts"],
        "standingInputReceipt": h,
        "originalComparisonReceipt": original_pin,
        "bridgeReceipt": bridge_pin,
        "privateAlignmentPin": source["privateAlignmentPin"],
        "prideForecastPin": forecast,
        "orderedPin": pin(ordered),
        "agencyCW": gate["CW"],
        "agencyKappa": gate["value"],
        "roster": len(x),
        "draws": 2000,
    }
    write(out / "input.json", inputs)
    builds = []
    for key, func in (("a", compare), ("b", direct)):
        result = func(x, y, w, mark, gate["CW"], check)
        write(out / f"build-{key}.json", result)
        builds.append(result)
    return inputs, builds
