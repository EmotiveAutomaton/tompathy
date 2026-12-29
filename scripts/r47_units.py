"""Registered CPU units. Keep controls and live outcomes separate."""


def compute(w, root, name, check):
    if name == "TP275-ext-near":
        from r47_near import run as nearest

        return nearest(root, check)
    if name == "TP275-panels":
        from r47_multi import run as multi

        return multi(root, check)
    if name in {"TP277-ext-edge", "TP276-ext-shock"}:
        from r47_edge import run as followup

        return followup(root, name, check)
    if name in {"TP275-opt-dices990", "TP280-opt-multipico"}:
        from r47_ratings import run as ratings

        return ratings(root, name, check)
    if name in {"TP277-layer-cone-atlas", "TP277-ext-carrier"}:
        from r47_atlas import run as atlas

        return atlas(root, name, check)
    if name in {"TP276-deep", "TP278-deep"}:
        from r47_append import run as append

        return append(root, name, check)
    if name in {"TP276-anchors", "TP276-rooms-w"}:
        from r47_games import run as games

        return games(w, root, name, check)
    if name in {"TP278-cal", "TP278-transport"}:
        from r47_transport import controls, evaluate

        return (controls if name == "TP278-cal" else evaluate)(root, check)
    if name in {"TP275-bind", "TP276-bind", "TP278-bind"}:
        from r47_rooms import wbind

        return wbind(w, root, name, check)
    if name == "TP276-cal":
        from r47_rooms import calibrate

        return calibrate(root, check)
    if name == "TP277-switch":
        from r47_switch import run as switches

        return switches(root, check)
    if name in {"TP280-bind", "TP280-cal", "TP280-laughter-pragmatics"}:
        from r47_laugh import run as laughter

        return laughter(root, name, check)
    if name == "TP277-cone":
        from r47_cone import run as conic

        return conic(root, check)
    if name in {"TP277-bind", "TP277-cal", "TP277-deep"}:
        from r47_voice import run

        return run(root, name, check)
    raise ValueError("No operator for " + name)
