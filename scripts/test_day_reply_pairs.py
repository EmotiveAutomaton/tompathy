import day_reply_pairs as first
import day_reply_pairs_b as second
from day_reply_run import distributions, threshold


def test_calibration_ties_and_missing_controls():
    x = np.array([0, 1, 1, 1, -4, 8, 1, 20])
    calibration = np.arange(len(x)) < 4
    cut, mask = threshold(x, calibration)
    assert cut == 1
    np.testing.assert_equal(np.flatnonzero(mask), [5, 7])
    values = np.arange(36, dtype=float).reshape(3, 2, 6)
    values[0, 0, 0] = np.nan
    values[:, 0, 1] = np.nan
    result = distributions(values)
    assert result[0][0]["valid"] == 2 and result[0][0]["band"][1] == 18
    assert result[0][1] == {"valid": 0, "se": None, "band": None}


import numpy as np


def test_direct_address_multiple_replies_and_unanswered_messages():
    # B answers A twice but only the first A message counts as answered.
    parent = np.array([-1, 0, 1, 1, 2, 1, 1, 0, -1, 8, 8, 0])
    who = np.array([1, 0, 1, 1, 0, 2, 0, 2, 4, 4, 0, 3])
    conv = np.array([0] * 8 + [1] * 4)
    held = np.array([True] * 12)
    blank = np.zeros(len(who), bool)
    blank[5] = True
    flags = who == 1
    angry = np.arange(len(who)) % 3 == 1
    cases = []
    for calc in (first, second):
        design, coverage = calc.prepare(parent, who, conv, blank, held)
        assert coverage == {
            "messages": 12,
            "heldMessages": 12,
            "heldRoots": 2,
            "heldCrossConversation": 1,
            "heldSameSpeaker": 2,
            "heldBlankEndpoints": 1,
            "heldEligibleEdges": 6,
        }
        counts = calc.counts(design, angry, flags)
        assert counts[1, :, :, 1].sum() == 2
        assert np.all(counts[:, :, :, 0].sum(axis=(1, 2)) == 6)
        per_writer, writers = calc.per_writer(design, angry, flags, who)
        np.testing.assert_equal(per_writer.sum(0), counts)
        cases.append((counts, per_writer, writers, calc.contrasts(counts)))
    for a, b in zip(*cases, strict=True):
        np.testing.assert_equal(a, b)
