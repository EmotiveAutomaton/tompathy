"""Foreground Round 44 intake only. No scoring process, fitting or inference.

Use beside TP183 for the supervised projection, blind reader manifests and
source inventory. Heavy calculations run through the counted card lanes.
"""
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import word_table_lane as lane
from w39_lock import check
from w39_week42_r44 import ADDENDUM_PIN, BUNDLE_PIN, PACKET_PIN
from w39_week42_r44_bind import bind, frozen

REV = "5938f02d99aa73cddcb409f3b12ce36d556a8d92"


def prepare(week, names, host):
    allow = {"workstation": {"TP185-bind", "TP185-coping-table", "TP189-list-W"},
             "spark": {"TP189-list-B"}}
    if not names or set(names) - allow[host]:
        raise ValueError("Not a foreground inventory")
    if os.name == "nt":
        import ctypes
        if not ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000):
            raise OSError("Cannot set below-normal priority")
    else:
        os.nice(8)
    root = Path(__file__).resolve().parent
    code = {p.name: lane.pin(p) for p in root.glob("w39_week42_r44*.py")}
    for name in names:
        check(week)
        dest = week / "cards" / name
        dest.mkdir(exist_ok=True, parents=True)
        path = dest / "result.json"
        if path.is_file():
            data = lane.read(path)
            if data["unit"] != name or data["registration"] != REV or data["code"] != code:
                raise ValueError("Check existing intake")
        else:
            start = lane.now()
            before = time.monotonic()
            data = bind(week, name, dest, lambda: check(week))
            check(week)
            data.update(unit=name, intakeOnly=True, host=host, code=code, started=start, ended=lane.now(),
                        seconds=time.monotonic()-before, packetPin=PACKET_PIN, addendumPin=ADDENDUM_PIN,
                        bundlePin=BUNDLE_PIN, registration=REV)
            frozen(path, (json.dumps(data, sort_keys=True, allow_nan=False)+"\n").encode())
        print(json.dumps({k: data[k] for k in ("unit", "orderedIds", "counts", "passed", "seconds")
                          if k in data} | {"pin": hashlib.sha256(path.read_bytes()).hexdigest()}))


if __name__ == "__main__":
    prepare(Path(sys.argv[1]).resolve(), sys.argv[3:], sys.argv[2])
