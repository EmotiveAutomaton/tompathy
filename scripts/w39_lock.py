"""Round 39's only wall-clock authority, shared by runners and their units."""

import os
import shutil
import time
from pathlib import Path

END = 1796486400
BLOCK_SECONDS = 6 * 3600


class SafetyStop(RuntimeError):
    pass


class Park(RuntimeError):
    pass


def check(week, block=None):
    if time.time() >= END:
        raise SafetyStop("Week cutoff")
    if any(
        (p / name).exists()
        for p in (week, block or week)
        for name in ("STOP", "SAFETY_STOP")
    ):
        raise SafetyStop("Owner or safety stop")
    if shutil.disk_usage(week).free < 20 * 2**30:
        raise SafetyStop("Private output disk below the 20 GiB research floor")
    signal = os.environ.get("W39_PARK")
    if signal and Path(signal).exists():
        raise Park("Cooperative handoff")
