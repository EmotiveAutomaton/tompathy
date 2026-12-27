"""Extend audited CPU menus in roster order, with both scales on the same slice."""

import hashlib
import re
import time
from pathlib import Path

import r46_transfer as tr
from r46_lock import IDENTITY
from r46_transfer import g, lane, small

COMPONENT = "small-range-v1"
SCALES = ("smol", "qwen")
SIZE = dict(zip(tr.UNITS, (1198, 1633), strict=True))
GROUP = 20


def next_ranges(results):
    """Use only verified boundaries. Never select cases by the generated answers."""
    if list(results) not in (tr.UNITS, tr.UNITS[1:]):
        raise ValueError("Missing or reordered CPU study")
    active = {}
    starts = set()
    for u, r in results.items():
        if r["component"] == tr.PREFIX:
            i, j = 0, GROUP
        elif r["component"] == COMPONENT:
            i, j = r["start"], r["end"]
        else:
            raise ValueError("Unexpected predecessor")
        if (
            r["available"] != SIZE[u]
            or r["primary"] is not False
            or set(r["models"]) != set(SCALES)
            or type(i) is not int
            or i < 0
            or i % GROUP
            or type(j) is not int
            or j != min(i + GROUP, SIZE[u])
            or i >= j
        ):
            raise ValueError("Invalid predecessor range")
        starts.add(i)
        for row in r["models"].values():
            if (
                row["menus"] != j - i
                or row["calls"] != (j - i - row["excluded"]) * tr.WIDTH[int(u[2:5])]
            ):
                raise ValueError("Partial scale coverage")
        if j < SIZE[u]:
            active[u] = (j, min(j + GROUP, SIZE[u]))
    if len(starts) != 1 or (len(results) == 1 and min(starts) < SIZE[tr.UNITS[0]]):
        raise ValueError("Studies lost alignment")
    return active


def parent(root, plan):
    """Check the prior signed-off component and both human-fit pins in place."""
    ref = plan["previous"]
    block = ref["block"]
    if not re.fullmatch(r"dec26a-b[0-9]{2,}", block) or block == plan["block"]:
        raise ValueError("Invalid parent block")
    folder = root / block
    assert lane.pin(folder / "plan.json") == ref["plan"]
    p = lane.read(folder / "plan.json")
    assert p["block"] == block and plan["lane"] == "cpu"
    assert plan["identity"] == IDENTITY and plan["component"] == COMPONENT
    for name in (
        "identity",
        "packet",
        "refs",
        "lane",
        "gatePins",
        "cpuModels",
        "humanPins",
    ):
        assert plan[name] == p[name]
    assert lane.pin(root / "cpu-models-v1/verified.json") == plan["cpuModels"]
    assert set(plan["humanPins"]) == {"TP268-human", "TP269-human"}
    for name, pin in plan["humanPins"].items():
        assert lane.pin(root / "results" / (name + ".json")) == pin
    g.validate(root, plan["gatePins"])
    owner = lane.read(folder / "owner.json")
    for marker in ("done", "released"):
        assert lane.read(folder / (marker + ".json"))["owner"] == owner
    assert set(p["units"]) == set(ref["pins"])
    previous = {}
    for u in p["units"]:
        assert u in SIZE
        f = folder / "components" / (u + ".json")
        assert lane.pin(f) == ref["pins"][u]
        row = lane.read(f)
        assert row["plan"] == ref["plan"] and row["block"] == block
        assert (
            row["owner"] == owner and row["unit"] == u and row["identity"] == IDENTITY
        )
        previous[u] = row["result"]
        assert previous[u]["component"] == p["component"]
    spans = next_ranges(previous)
    if not spans or list(spans) != plan["units"]:
        raise ValueError("Unexpected continuation queue")
    return previous, spans


def chain(folder, cases):
    h = hashlib.sha256()
    for index, _, _ in cases:
        h.update(bytes.fromhex(lane.pin(folder / f"{index:05}.json")))
    return h.hexdigest()


class _VerificationVocabulary:
    """Cache only the size of the pinned tokenizer during one record check."""

    def __init__(self, tokenizer):
        self.size = len(tokenizer)
        self.decode = tokenizer.decode

    def __len__(self):
        return self.size


def verify_record(record, spec, key, n, index, requests, ids, tok):
    # On Spark get_vocab_size(with_added_tokens=True) is expensive per token.
    # Keep the frozen verifier's exact ID, decoding, completion and hash checks.
    vocab = _VerificationVocabulary(tok)
    counts = tr.verify_menu(record, spec, key, n, index, requests, ids, vocab)
    if len(tok) != vocab.size:
        raise ValueError("Tokenizer size changed during verification")
    return counts


def materialize(folder, base, n, key, spec, tok, chosen, check, progress, audit):
    """Advance through previously unseen IDs. Audit mode cannot load weights or write."""
    model = None
    counts = [0] * 5
    seconds = 0.0
    for j, (index, row, multi) in enumerate(chosen, 1):
        check()
        path = folder / f"{index:05}.json"
        requests, ids = tr.encode(tok, index, n, row, multi)
        if not path.exists() and not audit:
            lengths = dict(zip(requests, map(len, ids), strict=True))
            values = None
            start = time.monotonic()
            if small.fits(lengths, n, key):
                if model is None:
                    model = tr.load_model(base / key, check)
                    start = time.monotonic()
                answers = tr.sample(
                    model,
                    ids,
                    [s for _, s in requests.values()],
                    spec["eos"],
                    len(tok),
                    check,
                )
                values = {
                    k: {"ids": t, "textPin": lane.string_pin(tr.decoded(tok, t))}
                    for k, t in zip(requests, answers, strict=True)
                }
            record = {
                "binding": g.h(spec),
                "index": index,
                "tokensIn": g.h(ids),
                "requests": g.h(list(requests.items())),
                "lengths": lengths,
                "values": values,
                "seconds": time.monotonic() - start,
            }
            verify_record(record, spec, key, n, index, requests, ids, tok)
            lane.write(path, record)
        record = lane.read(path)
        part = verify_record(record, spec, key, n, index, requests, ids, tok)
        counts = [x + y for x, y in zip(counts, part, strict=True)]
        seconds += record["seconds"]
        if not audit:
            progress(j, counts, seconds)
    return {
        "binding": g.h(spec),
        "chain": chain(folder, chosen),
        "menus": len(chosen),
        "excluded": counts[0],
        "calls": counts[1],
        "missing": counts[2],
        "capped": counts[3],
        "tokens": counts[4],
        "seconds": seconds,
    }


def run(root, unit, plan, check, audit=False):
    import torch
    import transformers

    old, spans = parent(root, plan)
    start, end = spans[unit]
    n = int(unit[2:5])
    cases = tr.menus(g.roster(root), n)
    base = root / "cpu-models-v1"
    models = {}
    for key in SCALES:
        check()
        folder = root / "small-cpu-v1" / str(n) / key
        pin, tok, eos = tr.model_context(base, key, check)
        spec = lane.read(folder / "binding.json")
        assert spec == {
            "identity": IDENTITY,
            "study": n,
            "key": key,
            "model": pin,
            "roster": g.h(cases),
            "limit": tr.LIMIT,
            "temperature": tr.TEMPERATURE,
            "eos": eos,
            "torch": str(torch.__version__),
            "transformers": transformers.__version__,
            "implementation": {
                f.name: lane.pin(f)
                for f in map(Path, [g.__file__, small.__file__, tr.__file__])
            },
        }
        prior = old[unit]["models"][key]
        assert prior["binding"] == g.h(spec)
        assert prior["chain"] == chain(folder, cases[start - prior["menus"] : start])

        def progress(j, counts, seconds, scale=key):
            lane.write(
                root / plan["block"] / "progress.json",
                {
                    "model": scale,
                    "study": n,
                    "start": start,
                    "end": end,
                    "menus": j,
                    "total": end - start,
                    "calls": counts[1],
                    "seconds": seconds,
                    "tokens": counts[4],
                    "missing": counts[2],
                    "capped": counts[3],
                    "excluded": counts[0],
                },
            )

        models[key] = materialize(
            folder, base, n, key, spec, tok, cases[start:end], check, progress, audit
        )
    return {
        "component": COMPONENT,
        "start": start,
        "end": end,
        "models": models,
        "available": len(cases),
        "primary": False,
        "previous": plan["previous"]["pins"][unit],
    }
