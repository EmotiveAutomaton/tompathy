"""Independent construction of held conversation edges and binary reply tables."""

from collections import Counter

import numpy as np


def prepare(parent, person, conv, blank, held):
    coverage = Counter(
        dict.fromkeys(
            (
                "heldRoots",
                "heldCrossConversation",
                "heldSameSpeaker",
                "heldBlankEndpoints",
                "heldEligibleEdges",
            ),
            0,
        )
    )
    edges = []
    answered = set()
    for reply, (previous, keep) in enumerate(zip(parent, held, strict=True)):
        if not keep:
            continue
        if previous < 0:
            field = "heldRoots"
        elif conv[reply] != conv[previous]:
            field = "heldCrossConversation"
        elif person[reply] == person[previous]:
            field = "heldSameSpeaker"
        elif blank[reply] or blank[previous]:
            field = "heldBlankEndpoints"
        else:
            field = "heldEligibleEdges"
            edges.append((previous, reply))
            answered.add((previous, person[reply]))
        coverage[field] += 1
    coverage.update(messages=len(parent), heldMessages=sum(map(bool, held)))
    previous, reply = np.asarray(edges, dtype=int).reshape(-1, 2).T
    came_back = np.array(
        [(child, person[before]) in answered for before, child in edges], dtype=bool
    )
    return [(previous, reply, None), (reply, previous, came_back)], dict(coverage)


def cells(design, high, flags):
    for source, dest, answered in design:
        difference = flags[source].astype(int) - flags[dest].astype(int)
        rank = np.choose(difference + 1, [1, 2, 0])
        yes = high[dest] if answered is None else answered
        yield source, rank, high[source], yes


def counts(design, high, flags):
    result = np.zeros((2, 3, 2, 2), dtype=int)
    for endpoint, (_, rank, exposed, response) in enumerate(cells(design, high, flags)):
        encoded = (rank * 2 + exposed) * 2 + response
        bins = np.bincount(encoded, minlength=12).reshape(3, 2, 2)
        result[endpoint, :, :, 0] = bins.sum(axis=2)
        result[endpoint, :, :, 1] = bins[:, :, 1]
    return result


def per_writer(design, high, flags, person):
    writers = np.unique(np.concatenate([person[index] for index, _, _ in design]))
    result = np.zeros((len(writers), 2, 3, 2, 2), dtype=int)
    for endpoint, (source, rank, exposure, positive) in enumerate(
        cells(design, high, flags)
    ):
        who = np.searchsorted(writers, person[source])
        ix = (who, endpoint, rank, exposure.astype(int))
        np.add.at(result[..., 0], ix, 1)
        np.add.at(result[..., 1], ix, positive.astype(int))
    return result, writers


def contrasts(tables):
    totals, success = tables[..., 0], tables[..., 1]
    with np.errstate(invalid="ignore", divide="ignore"):
        effect = success[..., 1] / totals[..., 1] - success[..., 0] / totals[..., 0]
    return np.stack(
        [
            effect[..., 0],
            effect[..., 1],
            effect[..., 2],
            effect[..., 0] - effect[..., 1],
            effect[..., 0] - effect[..., 2],
            effect[..., 1] - effect[..., 2],
        ],
        axis=-1,
    )


def weighted_draws(weights, sampler, count):
    n = len(weights)
    selected = sampler.multinomial(n, [1 / n] * n, size=count)
    result = np.tensordot(selected, weights, axes=(1, 0))
    return contrasts(result)


def band(values):
    finite = np.sort(values[np.isfinite(values)])
    n = len(finite)
    if n == 0:
        return {"valid": 0, "band": None, "se": None}
    bounds = np.interp(np.array([0.025, 0.5, 0.975]) * (n - 1), np.arange(n), finite)
    se = np.sqrt(np.sum((finite - finite.mean()) ** 2) / (n - 1)) if n > 1 else None
    return {"valid": n, "band": bounds.tolist(), "se": se}
