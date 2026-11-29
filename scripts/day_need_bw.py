"""Compare B and W on the completed need-mark roster using previously verified reader rows."""

import numpy as np
from day_cpu import DAY
from day_g16_coverage import INPUT, Q35
from day_land_ceilings import verified
from day_need import CHANGE, NEEDS
from day_need_agreement import calculate_bw
from day_need_agreement_check import verify_bw
from rapid_head_check import bound, pin, read
from rapid_land import PUBLIC
from word_table_lane import write

PRIOR = "f4668957dc1c2e2061404e673ae55c44954e43b6558672f7e3baa2b688feba67"


def paired(left, right, writer, fn, check):
    if left.shape != right.shape or left.shape != (len(writer), 2):
        raise ValueError("Different ordered need and change arrays")
    valid_left = left[:, 0] >= 0
    valid_right = right[:, 0] >= 0
    ok = valid_left & valid_right
    row = {
        "reports": len(writer),
        "BValid": int(valid_left.sum()),
        "WValid": int(valid_right.sum()),
        "paired": int(ok.sum()),
    }
    for mat in (left, right):
        if not np.array_equal(mat[:, 0] < 0, mat[:, 1] < 0) or not all(
            np.isin(mat[:, j], [-1, *range(n)]).all()
            for j, n in enumerate([len(NEEDS), len(CHANGE)])
        ):
            raise ValueError("Need and change encodings differ")
    for j, (field, n) in enumerate((("need", len(NEEDS)), ("change", len(CHANGE)))):
        if not ok.any():
            row[field] = {
                "tier": "unavailable",
                "n": 0,
                "writers": 0,
                "confusion": np.zeros((n, n), int).tolist(),
                "kappa": {"value": None, "interval": None, "validDraws": 0},
            }
        else:
            row[field] = fn(
                left[ok, j].astype(int), right[ok, j].astype(int), writer[ok], n, check
            )
    return row


def run(out, check, plan):
    h, receipt, _ = verified("TP88-agreement-confirm")
    g = read(
        bound(
            PUBLIC / "readers-g16-need-coverage-2026-11.json", plan["verifiedWCoverage"]
        )
    )
    binding = read(
        bound(DAY / "G16-verification/binding.json", plan["verifiedWBinding"])
    )
    src = receipt["source"]
    if (
        h != PRIOR
        or src["jobs"]["Q35"] != Q35
        or src["arms"]["B"]["inputPin"] != INPUT
        or binding["orderedInputPin"] != INPUT
        or g["inputPin"] != INPUT
        or g["sourceReceiptPin"] != binding["sourceReceiptPin"]
        or g["sourceReceiptPin"] != pin(DAY / "jobs/G16/receipt.json")
        or src["needLabels"] != list(NEEDS)
        or src["changeLabels"] != list(CHANGE)
        or binding["needOrder"] != list(NEEDS)
        or binding["changeOrder"] != list(CHANGE)
    ):
        raise ValueError("Reader identities, label order or ordered roster differs")
    w = np.load(
        bound(DAY / "G16-verification/marks.npy", binding["arrayPin"]),
        allow_pickle=False,
    )
    with np.load(
        bound(DAY / "TP88-agreement-confirm-a/need-marks.npz", src["panelPin"]),
        allow_pickle=False,
    ) as z:
        b = np.concatenate((z["edB"], z["enventB"]))
        writer = np.concatenate((z["edWriter"], z["enventWriter"]))
        if (
            not (z["edBSelected"].all() and z["enventBSelected"].all())
            or len(z["edB"]) != 24850
            or len(z["enventB"]) != 6600
        ):
            raise ValueError("Incomplete original B panel")
        if np.intersect1d(z["edWriter"], z["enventWriter"]).size:
            raise ValueError("Writers must stay separate across corpora")
    for panel, part in (("ed", w[:24850]), ("envent", w[24850:])):
        if (len(part), int((part[:, 0] >= 0).sum())) != (
            g["panels"][panel]["rows"],
            g["panels"][panel]["valid"],
        ):
            raise ValueError("W valid counts changed")
    source = {
        "originalBCReceipt": h,
        "BReceipt": Q35,
        "WReceipt": g["sourceReceiptPin"],
        "orderedInputPin": INPUT,
        "BPanelPin": src["panelPin"],
        "WPanelPin": binding["arrayPin"],
        "draws": 2000,
    }
    write(out / "input.json", source)
    builds = []
    for key, fn in (("a", calculate_bw), ("b", verify_bw)):
        result = {
            name: paired(b[part], w[part], writer[part], fn, check)
            for name, part in (
                ("ed", slice(0, 24850)),
                ("envent", slice(24850, None)),
                ("combined", slice(None)),
            )
        }
        write(out / f"build-{key}.json", result)
        builds.append(result)
    return source, builds
