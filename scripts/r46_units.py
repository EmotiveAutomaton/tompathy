"""Dependency checks run inside the admitted worker, before each unit."""

import os

import word_table_lane as lane
from r46_lock import IDENTITY


def compute(w, root, name, check):
    import r46_bind

    which, part = name.split("-", 1)
    n = int(which[2:])
    host = "W" if os.name == "nt" else "B"
    if name not in lane.read(root / "registration.json")["units"]:
        raise ValueError("Unregistered unit")

    def prior(u):
        rec = lane.read(root / "results" / (u + ".json"))
        assert rec["identity"] == IDENTITY and rec["unit"] == u
        return rec["result"]

    if part in ("bind", "cal", "deep"):
        if part != "deep":
            assert host == ("B" if n in (268, 269, 271) else "W")
        if part == "bind":
            return r46_bind.bind(w, root, n, check)
        from r46_cal import calibrate

        if part == "cal":
            assert prior(which + "-bind")["eligible"]
        return calibrate(n, root, check, part == "deep")
    if name == "TP268-poles":
        assert host == "B" and prior("TP268-bind")["eligible"]
        from r46_router import poles

        return poles(root, check)
    import r46_wave

    return r46_wave.compute(w, root, host, name, check, prior)
