"""Frozen splitter for all dec21a text positions. English punctuation, no reader."""

import re

import numpy as np
from scipy.stats import rankdata


def measure(text):
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if re.match(r"^(?:--(?:$|\s)|~{3,}|sent from my\b)", line, re.IGNORECASE):
            break
        if not line or re.match(
            r"^(?:[>:|#*={<>;]|\[\[(?:file|image|category):)", line, re.IGNORECASE
        ):
            continue
        line = re.sub(
            r"\[\[user(?: talk)?:.*$|\d\d:\d\d,\s+\d{1,2}\s+\w+\s+\d{4}.*$",
            "",
            line,
            flags=re.IGNORECASE,
        )
        rows.append(line)
    s = re.findall(r"[^.!?\n]+[.!?]*", "\n".join(rows))
    words = [
        (
            len(re.findall(r"[^\W_]+(?:['’\-][^\W_]+)*", x)),
            int(x.strip().endswith((".", "!"))),
        )
        for x in s
    ]
    words = [x for x in words if x[0]]
    if not words:
        return np.full(4, np.nan)
    n, final = np.array(words).T
    slope = np.nan
    if len(n) >= 4 and np.ptp(n):
        slope = np.corrcoef(rankdata(n), np.arange(len(n)))[0, 1]
    return np.array([n.mean(), slope, final.mean(), np.log(n.sum())])


def fixture():
    a = measure(
        "> A quote.\nOne. Two words! Three whole words? Four words go here.\n-- signed"
    )
    np.testing.assert_allclose(a, [2.5, 1, 0.75, np.log(10)])
    assert np.isnan(measure("== title ==\n: quote")).all()
