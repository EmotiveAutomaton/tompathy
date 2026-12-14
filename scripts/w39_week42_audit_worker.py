"""Keep the resource checks active during long audit fits."""

import importlib
import os
import sys
from pathlib import Path

import word_table_lane as lane
from w39_cpu import guarded_child
from w39_lock import check as check_lock

SOURCES = {
    "TP181-TP54": "w39_week42_control",
    "TP181-TP54-paired": "w39_week42_control_pair",
    "TP181-TP83": "w39_week42_responsibility",
    "TP176-count-halves": "w39_week42_writer_halves",
    "TP181-TP10-unseen": "w39_week42_unseen",
    "TP181-TP35-suddenness": "w39_week42_topup_audit_sudden",
}


def identity(unit):
    return {"unit": unit, "workerPin": lane.pin(Path(__file__).with_name(SOURCES[unit] + ".py"))}


def measure(week, name, dest, check):
    output = dest / "operator-result.json"
    if not output.exists():
        code = guarded_child([sys.executable, "-B", __file__, str(week), name], check)
        if code:
            raise RuntimeError(f"{name} worker stopped before returning its audit")
    data = lane.read(output)
    if any(data[k] != v for k, v in identity(name).items()):
        raise ValueError("Audit worker mismatch")
    return data


if __name__ == "__main__":
    week, unit = Path(sys.argv[1]), sys.argv[2]
    module = importlib.import_module(SOURCES[unit])
    value = module.measure(week, lambda: check_lock(week, Path(os.environ["W39_BLOCK_DIR"])))
    lane.write(week / "cards" / unit / "operator-result.json", {**value, **identity(unit)})
