"""TP79 directed reply and return-to-addressee tables, using indexed message records."""

import numpy as np


def prepare(parent, person, conv, blank, held):
    msg = np.arange(len(parent))
    has_parent = parent >= 0
    prev = np.where(has_parent, parent, msg)
    cross = has_parent & (conv != conv[prev])
    same = has_parent & ~cross & (person == person[prev])
    unusable = has_parent & ~cross & ~same & (blank | blank[prev])
    usable = has_parent & ~cross & ~same & ~unusable
    child = msg[usable & held]
    before = parent[child]
    # In a three-message exchange, the last speaker must be the original addressee.
    grand = parent[before]
    acknowledged = (grand >= 0) & (person[child] == person[np.maximum(grand, 0)])
    answered = np.zeros(len(parent), bool)
    answered[before[acknowledged]] = True
    return {
        "returns": (before, child, None),
        "answers": (child, before, answered[child]),
    }, {
        "messages": len(msg),
        "heldMessages": int(held.sum()),
        "heldRoots": int((held & ~has_parent).sum()),
        "heldCrossConversation": int((held & cross).sum()),
        "heldSameSpeaker": int((held & same).sum()),
        "heldBlankEndpoints": int((held & unusable).sum()),
        "heldEligibleEdges": len(child),
    }


def observations(design, high, flags):
    for exposure, partner, outcome in design.values():
        relation = np.where(
            flags[exposure] == flags[partner], 2, np.where(flags[exposure], 0, 1)
        )
        cell = relation * 2 + high[exposure].astype(int)
        positive = high[partner] if outcome is None else outcome
        yield exposure, cell, positive


def counts(design, high, flags):
    rows = []
    for _, cell, positive in observations(design, high, flags):
        totals = np.bincount(cell, minlength=6)
        success = np.bincount(cell[positive], minlength=6)
        rows.append(np.stack((totals, success), axis=-1).reshape(3, 2, 2))
    return np.stack(rows)


def per_writer(design, high, flags, person):
    writers, owner = np.unique(
        np.concatenate([person[v[0]] for v in design.values()]), return_inverse=True
    )
    offset = 0
    totals = []
    for exposure, cell, positive in observations(design, high, flags):
        keys = owner[offset : offset + len(exposure)] * 6 + cell
        totals.append(
            np.stack(
                [
                    np.bincount(keys, minlength=len(writers) * 6),
                    np.bincount(keys[positive], minlength=len(writers) * 6),
                ],
                axis=-1,
            ).reshape(-1, 3, 2, 2)
        )
        offset += len(exposure)
    return np.stack(totals, axis=1), writers


def contrasts(tables):
    rate = np.divide(
        tables[..., 1],
        tables[..., 0],
        out=np.full(tables.shape[:-1], np.nan),
        where=tables[..., 0] > 0,
    )
    gap = rate[..., 1] - rate[..., 0]
    return np.concatenate(
        [
            gap,
            (gap[..., 0] - gap[..., 1])[..., None],
            (gap[..., 0] - gap[..., 2])[..., None],
            (gap[..., 1] - gap[..., 2])[..., None],
        ],
        axis=-1,
    )
