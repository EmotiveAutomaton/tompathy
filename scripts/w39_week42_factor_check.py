"""Audit saved point corrections without fitting or changing any operator output."""

import hashlib
import json
import sys
from pathlib import Path


def undefined_factors(result):
    """A requested correction needs a defined factor for each included score."""
    return [
        name for name, score in result.get("scores", {}).items()
        if isinstance(score, dict) and "factor" in score and score["factor"] is None
        and (score.get("lead_corrected") or {}).get("est") is not None
    ]


def flagged(node, path=()):
    if isinstance(node, list):
        for i, item in enumerate(node):
            yield from flagged(item, (*path, str(i)))
    if isinstance(node, dict):
        if isinstance(node.get("scores"), dict):
            missing = undefined_factors(node)
            if missing:
                yield {"path": list(path), "scores": missing}
        for key, item in node.items():
            yield from flagged(item, (*path, key))


def grid_sheet(aggregate, sheet):
    """Mark unavailable corrections in derived views. Never alter a source receipt."""
    panels = aggregate.get("panels", {})
    if not any(undefined_factors(p.get("result", {})) for p in panels.values()):
        return sheet
    cols = ["Forecast", "Ordinary lead", "Lower 95%", "Upper 95%", "Corrected lead",
            "Lower 95%", "Upper 95%", "Added skill", "Lower 95%", "Upper 95%",
            "Ordinary lead shuffle passes", "Added shuffle passes"]
    rows = []
    for name, arm in panels.items():
        result = arm["result"]
        row = [name]
        for field in ("lead", "lead_corrected", "adds"):
            value = result["mean"].get(field)
            if not value or (field == "lead_corrected" and undefined_factors(result)):
                row.extend(["unavailable", "—", "—"])
            else:
                row.extend(value[k] for k in ("est", "lo", "hi"))
        rows.append(row + [result["shuffles"][k] for k in ("leads", "adds")])
    r = next(row for row in rows if row[0] == aggregate["primary"])
    headline = (f"Primary ordinary lead {r[1]:.5f} [{r[2]:.5f}, {r[3]:.5f}]. "
                f"Added skill {r[7]:.5f} [{r[8]:.5f}, {r[9]:.5f}]. "
                f"Corrected lead {r[4]}.")
    note = (" A missing correction factor caused the operator to assign a perfect score to "
            "the comparison. The affected corrected estimates, intervals and shuffle counts "
            "in the original receipt are unusable. Ordinary lead and added skill are unaffected.")
    return dict(sheet, columns=cols, rows=rows, headline=headline, limit=sheet["limit"] + note)


def audit(directory):
    inputs, flagged_units = {}, {}
    for path in sorted(directory.glob("block-*/results/*.json")):
        payload = path.read_bytes()
        unit = json.loads(payload)
        inputs[path.relative_to(directory).as_posix()] = hashlib.sha256(payload).hexdigest()
        affected = list(flagged(unit.get("aggregate")))
        if affected:
            flagged_units[unit["unit"]] = affected
    return {"inputPins": inputs, "flaggedUnits": flagged_units,
            "scope": "Finite reported point corrections with an explicitly null factor. Saved summaries do not expose factors for individual bootstrap draws or shuffles."}


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1])), sort_keys=True, indent=2))
