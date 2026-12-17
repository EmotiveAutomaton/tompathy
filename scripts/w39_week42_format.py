"""Paired finished-work codes under the pilot and expansion formats. No inference calls."""
import json
import time
from collections import Counter

import numpy as np

REG = "a63f5eca267813f43e652c61c569aba58784e36b1ca42029251733b594860cb1"
RUNS = {
    "B": ("Q78", "Q84", "21005d6ba1de332d328337d247507ea002f139581627e10fcbeca3021262e692"),
    "W": ("G48", "G59", "ef46c6612fdfa15f8447c056b10739b1c25d36f903f7a64f8ba70902b1ad1267"),
}


def metrics(t):
    nn, ny, yn, yy = map(int, t)
    n = nn + ny + yn + yy
    if n == 0:
        return None, None, None
    expected = (nn+ny)*(nn+yn) + (yy+yn)*(yy+ny)
    den = n*n - expected
    return ((nn+yy)/n, (n*(nn+yy)-expected)/den if den else None, (ny-yn)/n)


def tabulate(a, b):
    if len(a) != len(b) or len(a) % 2 or not len(a):
        raise ValueError("Expected paired sides in battle order")
    x = np.asarray(a, int)
    y = np.asarray(b, int)
    if not np.isin([x, y], [-1, 0, 1]).all():
        raise ValueError("Unknown code")
    both = (x >= 0) & (y >= 0)
    coverage = dict(both=int(both.sum()), pilotOnly=int(((x >= 0) & (y < 0)).sum()),
                    expansionOnly=int(((x < 0) & (y >= 0)).sum()),
                    neither=int(((x < 0) & (y < 0)).sum()))
    cells = np.zeros((len(x), 4), int)
    cells[np.flatnonzero(both), (2*x+y)[both]] = 1
    return coverage, cells.reshape(-1, 2, 4).sum(axis=1)


def fixture():
    a = [0, 1, 1, 0]
    rev = [1, 0, 0, 1]
    assert metrics(tabulate(a, a)[1].sum(axis=0)) == (1., 1., 0.)
    assert metrics(tabulate(a, rev)[1].sum(axis=0)) == (0., -1., 0.)
    assert metrics([2, 0, 0, 0]) == (1., None, 0.)
    missing, cells = tabulate([-1, 1, -1, 0], [-1, -1, 0, 1])
    assert list(missing.values()) == [1, 1, 1, 1] and cells.tolist() == [[0]*4, [0, 1, 0, 0]]
    assert metrics(cells.sum(axis=0)) == (0., 0., 1.)


def compare(a, b, check):
    coverage, paired = tabulate(a, b)
    table = paired.sum(axis=0)
    rng = np.random.default_rng(42162)
    draws = []
    for i in range(2000):
        if i % 200 == 0:
            check()
        draws.append(metrics(paired[rng.integers(len(paired), size=len(paired))].sum(axis=0)))
    estimates = {}
    for field, point, col in zip(("agreement", "kappa", "yesChange"), metrics(table),
                                 zip(*draws, strict=True), strict=True):
        finite = [v for v in col if v is not None]
        estimates[field] = dict(point=point, undefined=len(draws)-len(finite),
                                interval=np.quantile(finite, [.025, .975]).tolist() if finite else None)
    return dict(battles=len(paired), coverage=coverage, paired=table.reshape(2, 2).tolist(),
                estimates=estimates, draws=len(draws), seed=42162)


def read_codes(folder, receipt, keys, fields, target=None):
    import word_table_lane as lane
    from rapid_gpu import require_pin
    from w39_leg40_gpu import hash_ids

    require_pin(folder/"rows.jsonl", receipt["rowsPin"])
    require_pin(folder/"protocol.json", receipt["protocolPin"])
    protocol = lane.read(folder/"protocol.json")
    if (lane.read(folder/"done.json") != receipt or receipt["rows"] != len(keys)
            or protocol["inputPin"] != hash_ids(keys) or protocol["schema"]["required"] != fields):
        raise ValueError("Ledger, order or question set differs")
    item = target or fields[0]
    answers = []
    reasons = Counter()
    with (folder/"rows.jsonl").open(encoding="utf8") as f:
        for i, (expected, row) in enumerate(zip(keys, map(json.loads, f), strict=True)):
            if (row["index"] != i or row["binding"] != receipt["protocolPin"] or row["id"] != expected):
                raise ValueError("Changed answer order or binding")
            record = row["values"]
            if record is None:
                answers.append(-1)
                reasons["budgetOrEmpty" if row["reason"] == "empty or full context uncertified" else "other"] += 1
            elif set(record) == set(fields) and record[item] in ("yes", "no"):
                answers.append(int(record[item] == "yes"))
            else:
                raise ValueError("Unknown saved answer")
    if len(answers)-answers.count(-1) != receipt["valid"]:
        raise ValueError("Usable counts changed")
    return answers, protocol, dict(reasons)


def bind(w, role, check):
    import word_table_lane as lane
    from rapid_gpu import require_pin
    from w39_leg40_gpu import hash_ids
    from w39_week42_battles import GATE_PIN, PILOT_PINS

    pilot, full, expected = RUNS[role]
    base = w/"jobs"/full
    require_pin(base/"done.json", expected)
    require_pin(w/"jobs"/pilot/"done.json", PILOT_PINS[role])
    s = lane.read(base/"done.json")
    if (s["gatePin"] != GATE_PIN or s["pilotReceipts"] != PILOT_PINS or s["warmCovariate"]
            or s["answerFields"] != ["finished"] or s["promptFields"] != ["wants_to_learn"]
            or s["battles"] != (5000 if role == "W" else 20000) or s["rows"] != s["battles"]*3):
        raise ValueError("Different scope")
    source = w/"week41/inputs/arena-expanded"
    require_pin(source/"source.json", s["sourcePin"])
    original = lane.read(source/"source.json")
    prompts = base/"to-5000"/(role+"-r42_learn")/"rows.jsonl"
    with prompts.open(encoding="utf8") as f:
        ids = [json.loads(line)["id"] for line in f]
    if (ids != sorted(set(ids)) or len(ids) != 5000
            or (role == "B" and s["orderPin"] != original["orderPin"])
            or (role == "W" and hash_ids(ids) != s["orderPin"])):
        raise ValueError("Original blind roster changed")
    first = lane.read(base/"first-5000.json")
    chunk = s["chunks"]["5000"]
    if (chunk != first["chunks"]["5000"] or first["orderPin"] != hash_ids(ids[:5000])
            or chunk["start"] != 0 or chunk["end"] != 5000):
        raise ValueError("Unbound first 5000")
    pilot_record = lane.read(w/"jobs"/pilot/"done.json")
    if (hash_ids(ids[:300]) != pilot_record["sourceOrderPin"] or
            pilot_record["blindedSourcePin"] != original["pilotSourcePin"]):
        raise ValueError("Different pilot")
    check()
    sides = [k+"-"+suffix for k in ids[:5000] for suffix in ("a", "b")]
    codes, protocol, missing = read_codes(base/"to-5000"/(role+"-r42_finished"),
                                          chunk["panels"]["r42_finished"], sides, ["finished"])
    check()
    _, _, reasons = read_codes(base/"to-5000"/(role+"-r42_learn"), chunk["panels"]["r42_learn"],
                               ids[:5000], ["wants_to_learn"])
    return sides, codes, protocol, dict(finished=missing, learn=reasons)


def measure(w, role, check):
    import word_table_lane as lane
    from w39_week42_gpu import BATTLE
    from w39_week42_battles import PILOT_PINS

    start = time.monotonic()
    fixture()
    pilot, full, expected = RUNS[role]
    keys, codes, protocol, _ = bind(w, role, check)
    folder = w/"jobs"/pilot
    arm = role+"-r42_battle"
    first = lane.read(folder/"done.json")["arms"][arm]
    old, prior, _ = read_codes(folder/arm, first, keys[:600], list(BATTLE), "finished")
    if (not all(prior[k] == protocol[k] for k in ("digest", "options", "think")) or
            any(BATTLE["finished"] not in p["prompt"] for p in [prior, protocol])):
        raise ValueError("Different model, settings or question")
    result = compare(old, codes[:600], check)
    return dict(result, registrationPin=REG, pins={pilot: PILOT_PINS[role], full: expected},
                fixturesPassed=4, seconds=time.monotonic()-start, exploratory=True)

