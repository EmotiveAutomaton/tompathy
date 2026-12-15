"""Match each Q83 interval to its original first-reader panel before analysis."""

import numpy as np
from rapid_gpu import require_pin
from w39_week42_lead import answer_panel

Q83_PIN = "f4f64dc096975d5084b80415723eb83a81ddc22cc33ddaa67aba7be66799fe03"
INTERVALS = {"G54": (0, 6693), "G55": (6693, 31543), "G56": (31543, 34486)}


def paired_source(week, job):
    start, stop = INTERVALS[job]
    root = week / "week42/inputs/appraisals/Q83/0-37486"
    require_pin(root / "manifest.json", Q83_PIN)
    answers, _ = answer_panel(week, "Q83", 37486)
    first, pins = answer_panel(week, job, stop - start)
    ids = list(answers)[start:stop]
    if list(first) != ids:
        raise ValueError("Reader panels have different text IDs or order")
    second = np.asarray([answers[key] for key in ids], float)
    return ids, np.asarray(list(first.values()), float), second, {job: pins, "Q83": Q83_PIN}
