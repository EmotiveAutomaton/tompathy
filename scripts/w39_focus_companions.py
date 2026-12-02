"""Registered companion checks for the promotion versus prevention comparison."""
import numpy as np


def compare(card, reading, focus, study, people, lengths, primary, check):
    import op_cell_contrast as op

    eligible = np.isin(focus, (1, 2))
    studies = np.unique(study[eligible])
    if len(people) != len(np.unique(people)):
        raise ValueError("Expected one observation per writer")
    for code, cell in ((2, "n_a_all"), (1, "n_b_all")):
        if np.sum(focus == code) != primary["result"][cell]:
            raise ValueError("Registered allocation count differs")
    word = primary["verdict"]["word"]
    details = {"eligible": int(eligible.sum())}

    def evaluate(mask, assignment, draws):
        check()
        result = op.run(reading[mask], assignment[mask] == 2, assignment[mask] == 1,
                        study[mask], people[mask], B=draws, seed=23)
        return result, op.verdict(result, "higher")["word"]

    if card == "TP110-TP92c-shuffles":
        rng = np.random.default_rng(23)
        indices = [np.flatnonzero(eligible & (study == s)) for s in studies]
        tallies = {}
        for _ in range(200):
            assignment = focus.copy()
            for idx in indices:
                assignment[idx] = rng.permutation(focus[idx])
            _, disposition = evaluate(np.ones_like(eligible), assignment, 200)
            tallies[disposition] = tallies.get(disposition, 0) + 1
        rate = tallies.get("met", 0) / 200
        return {"promotion": {"primary": word, "shuffles": 200, "counts": tallies,
                              "metShare": rate, "flag": rate > .10}}, details

    if card == "TP113-TP92c-length":
        median = float(np.median(lengths[eligible]))
        details.update(medianWords=median, eligibleAtMedian=int(np.sum(eligible & (lengths == median))))
        masks = {"below": lengths < median, "above": lengths > median}
    elif card == "TP113-TP92c-study":
        masks = {f"study-{int(s)}": study == s for s in studies}
    else:
        raise ValueError("Unregistered comparison")
    tables = {}
    for label, mask in masks.items():
        result, disposition = evaluate(mask, focus, 2000)
        tables[label] = {"result": result, "disposition": disposition, "primary": word,
                         "changed": disposition != word}
    return tables, details
