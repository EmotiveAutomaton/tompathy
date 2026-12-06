"""Run the bundle's open-source trait worlds at each bound writer and text count."""

import importlib.util
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin


def measure(week, unit, check):
    import op_trait_need as op

    slug = unit.rsplit("-", 1)[1]
    source = (
        week
        / {
            "events": "cards/TP139-events-tags/result.json",
            "stories": "week41/verified/19/TP139-stories.json",
            "negotiation": "cards/TP141-negotiation/result.json",
        }[slug]
    )
    observed = lane.read(source)
    if slug == "stories":
        n, texts = (
            observed["eligibleChangedWriters"],
            observed["eligibleChangedSentences"],
        )
    else:
        n = observed["dialogueRoles"] if slug == "negotiation" else observed["people"]
        texts = observed["texts"]
    script = week / "bundle41/pf_trait_need.py"
    test = lane.read(week / "week41/selftests/trait_need.json")
    require_pin(Path(op.__file__), test["sha256"])
    if slug == "negotiation" and (n, texts, observed["dialogues"]) != (
        2060,
        11919,
        1030,
    ):
        raise ValueError("Negotiation role roster differs")
    shape = (n, round(texts / n), 16)
    if not test["passed"] or (
        slug != "negotiation" and observed["operatorPin"] != test["sha256"]
    ):
        raise ValueError("Unbound parent or operator")
    spec = importlib.util.spec_from_file_location("source_trait_world", script)
    sim = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sim)
    if sim.op is not op or sim.N_REP != 5:
        raise ValueError("Unexpected bundle configuration")
    pins = {
        "source": lane.pin(source),
        "world": lane.pin(script),
        "operator": test["sha256"],
    }
    out = week / "cards" / unit
    sim.SHAPES["EVENTS"] = shape
    cells = [
        (ci, world, r, rel)
        for ci, (label, world, r, rel) in enumerate(sim.cells())
        if label == "EVENTS"
    ]
    rows = []
    for idx, (ci, world, r, rel) in enumerate(cells):
        per_route = {"topic": [], "direct": []}
        for rep in range(sim.N_REP):
            check()
            path = out / f"world-{ci:02}-{rep}.json"
            key = {"pins": pins, "shape": list(shape), "cell": ci, "rep": rep}
            if not path.exists():
                rng = np.random.default_rng([41, 3, ci, rep])
                v, person, traits, marks, _ = sim.make(rng, n, shape[1], world, r, rel)
                real = op.run(
                    v,
                    person,
                    traits,
                    marks=marks,
                    atlas=None,
                    k=16,
                    direct=True,
                    seed=1000 * ci + rep,
                    **sim.OPK,
                )
                results = {}
                for route in per_route:
                    calls = {
                        kind: op.verdict(
                            real,
                            kind,
                            m=sim.M_ASSIGN if kind == "assignment" else sim.M_PAIR,
                            route=route,
                        )["verdict"]
                        for kind in [
                            *[f"pair_{i}" for i in range(5)],
                            "diagonal",
                            "assignment",
                        ]
                    }
                    results[route] = [real[route], calls]
                lane.write(path, {"binding": key, "result": results})
            saved = lane.read(path)
            if saved["binding"] != key:
                raise ValueError("Saved constructed panel differs")
            for route, draws in per_route.items():
                draws.append(saved["result"][route])
            lane.write(
                out / "progress.json",
                {"rows": idx * sim.N_REP + rep + 1, "total": len(cells) * sim.N_REP},
            )
        for route, results in per_route.items():
            rows.append(
                {
                    "route": route,
                    "world": world,
                    "size": r,
                    "reliability": rel,
                    "trials": sim.N_REP,
                    "summaries": {
                        k: sim.fmt(v) for k, v in sim.summarize(results).items()
                    },
                }
            )
    return {
        "pins": pins,
        "peopleInSource": None if slug == "negotiation" else n,
        **({"dialogueRolesInSource": n} if slug == "negotiation" else {}),
        "observedTexts": texts,
        "shape": list(shape),
        "rows": rows,
        "shapeEdit": "The supplied open EVENTS branch keeps its cells, original cell indices, five replications, seed rule, two routes, five synthetic traits and verdict rules. Only writer count and rounded mean texts per writer change."
        + (
            " The negotiation sample counts dialogue roles and can include a person more than once."
            if slug == "negotiation"
            else " A single observed trait cannot verify a five-trait pairing."
        ),
    }
