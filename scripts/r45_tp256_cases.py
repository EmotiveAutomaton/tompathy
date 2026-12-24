"""Only the published diagnostic API. No sealed base is generated."""

from pathlib import Path

import word_table_lane as lane
from w39_dec19c_contracts import compile_cases

HOST = "W"
NEEDS = ()


def run(w, root, check):
    records, keys = compile_cases("diagnostic")
    assert len(records) == len(keys) == 192
    n = {
        (a, b): sum((bool(k["pressure"]), bool(k["revision"])) == (a, b) for k in keys)
        for a in (False, True)
        for b in (False, True)
    }
    assert min(n.values()) == max(n.values()) == 48
    return dict(
        eligible=True,
        diagnosticBases=48,
        variants=len(keys),
        compiler=lane.pin(Path(__file__).with_name("w39_dec19c_contracts.py")),
    )
