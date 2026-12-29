"""Registered CPU units. Keep controls and live outcomes separate."""


def compute(w, root, name, check):
    if name in {"TP277-bind", "TP277-cal", "TP277-deep"}:
        from r47_voice import run

        return run(root, name, check)
    raise ValueError("No operator for " + name)
