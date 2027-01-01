"""Constructed ledger checks. No new null worlds, human rows, models or workers."""

import unittest

import numpy as np
import r49_evidence as evidence


def support(status):
    route = {"supported": "discrete", "against": "continuous"}.get(status)
    sources = {
        k: {"status": status, "fittedSizes": [8] * 5} for k in evidence.temporal.SOURCES
    }
    return {
        "bank": {"passed": status is not None},
        "sources": sources if status else {},
        "phase": "support",
        "empirical": status is not None,
        "eligibleTarget": route,
        "partial": bool(route),
        "distilled": False,
        "liveQualified": False,
    }


def projection(route):
    return {
        "phase": "projection",
        "route": route,
        "temperature": 1.5 if route == "discrete" else None,
        "loss": "KL" if route == "discrete" else "mean squared error",
        "fits": [
            {"k": 8, "groups": g, "held": 100 * g, "baseline": 0.4, "head": 0.3}
            for g in (6, 6, 5, 5, 5)
        ],
        "counts": {"used": 2700, "short": 14989},
        "usedSides": 481,
        "over256": 5,
        "truncated": 3,
        "comparison": {
            "components": 27,
            "segments": 2700,
            "baseline": 0.4,
            "head": 0.3,
            "gain": 0.1,
            "ci95": [0.01, 0.15],
            "resamples": 2000,
        },
    }


class Release(unittest.TestCase):
    def test_report_routes_and_completion(self):
        for status in (None, "incomplete", "inconclusive"):
            x = support(status)
            self.assertIsNone(evidence.check_route(x))
            with self.assertRaises(ValueError):
                evidence.verify_coverage(projection("continuous"), x)
            with self.assertRaises(ValueError):
                evidence.check_route(dict(x, partial=True))
        for status, route in (("supported", "discrete"), ("against", "continuous")):
            x = support(status)
            self.assertEqual(evidence.check_route(x), route)
            evidence.verify_coverage(projection(route), x)
            with self.assertRaises(ValueError):
                evidence.check_route(dict(x, partial=False))
            with self.assertRaises(ValueError):
                evidence.check_route(dict(x, liveQualified=True))

    def test_bank_failure_cannot_authorize_speech(self):
        x = support("against")
        with self.assertRaisesRegex(ValueError, "invalid phase"):
            evidence.check_route(dict(x, bank={"passed": False}))
        with self.assertRaisesRegex(ValueError, "invalid phase"):
            evidence.check_route(dict(support(None), sources=x["sources"]))

    def test_coverage_checks(self):
        target = support("supported")
        p = projection("discrete")
        for key, value in (
            ("temperature", None),
            ("route", "continuous"),
            ("counts", {"used": 2700, "other": 14989}),
            ("truncated", 6),
            ("over256", 2701),
            ("loss", "wrong"),
            ("fits", p["fits"][:-1]),
            ("usedSides", 482),
            ("comparison", {**p["comparison"], "gain": -0.1}),
            ("comparison", {**p["comparison"], "baseline": 1.0}),
        ):
            with self.subTest(key=key), self.assertRaises(ValueError):
                evidence.verify_coverage({**p, key: value}, target)

    def test_coverage_pools_components_instead_of_folds(self):
        p = projection("continuous")
        p["fits"][0]["head"] += 0.27
        p["comparison"].update(head=0.36, gain=0.04)
        evidence.verify_coverage(p, support("against"))
        p["comparison"].update(head=0.354, gain=0.046)
        with self.assertRaisesRegex(ValueError, "weights"):
            evidence.verify_coverage(p, support("against"))

    def test_distinct_roles_and_correct_script(self):
        a = np.array([[0, 0, 1, 11], [1, 1, 2, 12], [2, 1, 3, 13]])
        loc = {
            f"q-{name}": np.array([i]) for i, name in enumerate(("fit", "tune", "test"))
        }
        evidence.breakdown(a, loc, "q", True)
        for values in ([0, 0], [-1], [3], [], [0.5], [1]):
            with self.assertRaises(ValueError):
                evidence.breakdown(a, {**loc, "q-test": np.array(values)}, "q", True)
        a[2, 3] = 11
        with self.assertRaisesRegex(ValueError, "overlap"):
            evidence.breakdown(a, loc, "q", True)
        evidence.breakdown(a, loc, "q", False)


if __name__ == "__main__":
    unittest.main()
