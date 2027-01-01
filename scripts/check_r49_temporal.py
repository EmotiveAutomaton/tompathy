"""Small constructed checks. No study seeds, speech corpora, lanes or model service."""

import copy
import hashlib
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import r49_cones as cones
import r49_evidence as evidence
import r49_temporal as temporal
from r49_units import compute


def check():
    pass


def fixture():
    rng = np.random.default_rng(17340)
    positions = {}
    parts = {}
    for i, (role, n) in enumerate(zip(cones.ROLES, (240, 96, 84), strict=True)):
        x = rng.normal(size=(n, 144))
        parts[role] = {"low": x}
        if role == "fit":
            parts[role].update(
                high=x[:, :40] + rng.normal(size=(n, 40)),
                form=rng.uniform(200, 1000, size=(n, 3)),
                voiced=np.ones(n, bool),
                burst=rng.normal(size=n),
            )
        positions[role] = np.column_stack(
            (
                i * 1000 + np.arange(n),
                np.zeros(n, int),
                10 * i + np.arange(n) % 4,
                -np.ones(n, int),
            )
        )
    return parts, positions


def folds(level, reference, halves):
    return {
        (i, h): {
            "available": True,
            "groups": np.arange(2) + i * 2,
            "ticks": 150,
            "observed": np.full((2001, 3), level),
            "q95": np.full((2, 3), reference),
            "median": np.full(3, reference - 0.05),
            "method": "fixture",
            "k": 8,
            "call": bool(level > reference),
            "erasureError": 1e-10,
        }
        for i in range(5)
        for h in halves
    }


class Temporal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts, cls.positions = fixture()
        cls.fit = cones.estimate(
            cls.parts, cls.positions, "constructed:temporal", check
        )

    def test_protocol_and_worker(self):
        protocol = Path("docs/exchange/r49/dec30a/TEMPORAL.md")
        self.assertEqual(temporal.lane.pin(protocol), temporal.PROTOCOL)
        with self.assertRaisesRegex(RuntimeError, "frozen workstation"):
            compute(None, Path("fixture"), temporal.UNIT, check)

    def test_affine_map_and_all_ticks(self):
        x = self.parts["fit"]["low"]
        self.assertTrue(np.allclose(self.fit["center"], x.mean(0)))
        self.assertEqual(self.fit["matrix"].shape, (144, 16))
        self.assertLess(json.loads(self.fit["details"])["erasureError"], 1e-6)
        # Roles other than fit carry neither a voice/energy filter nor a nuisance input.
        row = cones.replay(self.fit, self.parts, self.positions, "fixture:paired")
        self.assertEqual(row["ticks"], 84)
        self.assertEqual(row["observed"].shape, (2001, 3))
        self.assertEqual(len(json.loads(self.fit["details"])["grid"]), 120)

    def test_missing_formant_is_incomplete(self):
        train = copy.deepcopy(self.parts["fit"])
        train["form"][:, 0] = 0
        with self.assertRaisesRegex(cones.InsufficientPanel, "formant"):
            cones.transform(train, "constructed:temporal", check)

    def test_replay_detects_corruption(self):
        bad = copy.deepcopy(self.fit)
        bad["held"][0] *= 0.9
        with self.assertRaisesRegex(ValueError, "projection replay mismatch"):
            cones.replay(bad, self.parts, self.positions, "draw")
        report = json.loads(self.fit["details"])
        report["rivals"]["full"]["clouds"].pop()
        with self.assertRaisesRegex(ValueError, "invalid rival"):
            cones.verify_grid(report)

    def test_coalescing_and_recording_boundaries(self):
        repeated = {
            (0, None): self.positions,
            (1, None): {k: v[::-1] for k, v in self.positions.items()},
        }
        union, lookup = temporal.address_map(repeated)
        self.assertEqual(len(union), 420)
        for key in repeated:
            for role in cones.ROLES:
                np.testing.assert_array_equal(
                    union[lookup[key][role]], repeated[key][role]
                )
        bad = copy.deepcopy(repeated)
        bad[1, None]["fit"][0, 2] += 1
        with self.assertRaisesRegex(ValueError, "conflicting"):
            temporal.address_map(bad)
        clocks = np.repeat(np.arange(3), [2, 5, 1])[:, None]
        self.assertEqual(list(temporal.slices(clocks, 3)), [slice(0, 7), slice(7, 8)])

    def test_fold_cache_resume_and_binding(self):
        bank = {k: np.vstack([self.parts[r][k] for r in cones.ROLES]) for k in ("low",)}
        n = len(bank["low"])
        for key, val in self.parts["fit"].items():
            if key != "low":
                bank[key] = np.zeros((n, *val.shape[1:]), val.dtype)
                bank[key][: len(val)] = val
        positions = {
            k: v
            for k, v in zip(
                cones.ROLES, np.split(np.arange(n), [240, 336]), strict=True
            )
        }
        with TemporaryDirectory() as tmp:
            args = (
                Path(tmp),
                "fixture",
                0,
                None,
                "pin",
                bank,
                positions,
                self.positions,
                check,
            )
            with patch.object(cones, "estimate", return_value=self.fit) as op:
                a, h = temporal.fit_one(*args)
                b, g = temporal.fit_one(*args)
                self.assertEqual(op.call_count, 1)
                self.assertEqual(h, g)
                np.testing.assert_array_equal(a["observed"], b["observed"])
                with self.assertRaisesRegex(ValueError, "another dependency"):
                    temporal.fit_one(*args[:4], "different", *args[5:])

    def test_joint_intervals_and_rival_limits(self):
        halves = (0, 1)
        for v, expected in (
            (0.55, "supported"),
            (0.38, "inconclusive"),
            (0.25, "against"),
        ):
            rows = folds(v, 0.4, halves)
            result = cones.summarize(rows, halves)
            self.assertEqual(result["status"], expected)
            self.assertEqual(result["groups"], 10)
            self.assertEqual(result["ticks"], 1500)
            json.dumps(result, allow_nan=False)
        rows = folds(0.55, 0.4, halves)
        for r in rows.values():
            r["q95"][1, 2] = 0.58
        self.assertEqual(cones.summarize(rows, halves)["status"], "inconclusive")

    def test_same_component_in_both_halves_only(self):
        halves = (0, 1)
        rows = folds(0.6, 0.4, halves)
        rows[0, 1]["groups"][1] = 11
        with self.assertRaisesRegex(ValueError, "different components"):
            cones.summarize(rows, halves)
        rows[0, 1] = {"available": False, "reason": "unavailable"}
        self.assertEqual(cones.summarize(rows, halves)["status"], "incomplete")
        del rows[0, 1]
        with self.assertRaisesRegex(ValueError, "incomplete"):
            cones.summarize(rows, halves)

    def test_nested_source_and_cache_readback(self):
        pop = temporal.ticks.Population(
            np.arange(10), np.full(10, 40), np.arange(10), np.arange(10) % 5
        )

        def sample(_source, _inventory, addresses, _check):
            n = len(addresses)
            rng = np.random.default_rng(12345)
            return {
                "low": rng.normal(size=(n, 144)),
                "high": rng.normal(size=(n, 40)),
                "form": rng.uniform(100, 1200, (n, 3)),
                "voiced": np.ones(n, bool),
                "burst": rng.normal(size=n),
            }

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "wave125" / "fixture"
            source.mkdir(parents=True)
            path = source / "index.json"
            path.write_text(json.dumps([["tag", str(i), 160000] for i in range(10)]))
            receipt = {
                "panels": {
                    "fixture": {
                        "rows": 10,
                        "index": temporal.lane.pin(path),
                        "ticks": 400,
                    }
                }
            }
            args = (
                root,
                "fixture",
                receipt,
                None,
                root,
                "fixture",
                check,
                lambda **kw: None,
            )
            with (
                patch.object(temporal.ticks, "identify", return_value=pop),
                patch.object(
                    temporal.ticks, "materialize", side_effect=sample
                ) as materialize,
            ):
                original = temporal.panel(*args)
                self.assertEqual(original["ticks"], 400)
                self.assertEqual(original["groups"], 10)
                self.assertEqual(len(original["folds"]), 5)
                with patch.object(
                    cones, "estimate", side_effect=AssertionError("unexpected refit")
                ):
                    self.assertEqual(original, temporal.panel(*args))
                    replayed = evidence.replay_panel(
                        root, "fixture", original, "fixture", check
                    )
                    self.assertEqual(replayed["contrasts"], original["contrasts"])
                    for key, value in (
                        ("status", "forged"),
                        ("uniqueTicks", 399),
                        ("addresses", "bad-address"),
                        ("chunks", ["bad-chunk"]),
                        ("folds", {**original["folds"], "0-None": "bad-fit"}),
                    ):
                        with self.subTest(key=key), self.assertRaises(ValueError):
                            evidence.replay_panel(
                                root,
                                "fixture",
                                {**original, key: value},
                                "fixture",
                                check,
                            )
                materialize.assert_called_once()
                path.write_text("[]")
                with self.assertRaisesRegex(ValueError, "unsigned"):
                    temporal.panel(*args)

    def test_gate_cannot_fall_through(self):
        with (
            patch.object(temporal, "verify_bank", return_value=False),
            patch.object(temporal, "panel") as op,
        ):
            row = temporal.guarded(None, None, None, None, None, None, check, None)
            self.assertFalse(row["empirical"])
            self.assertIsNone(row["eligibleTarget"])
            op.assert_not_called()
        with (
            patch.object(temporal.scrub, "prerequisite", side_effect=FileNotFoundError),
            self.assertRaises(FileNotFoundError),
        ):
            temporal.verified_target(None, check)

    def test_only_spontaneous_result_can_enable_projection(self):
        for result, route in (
            ("inconclusive", None),
            ("incomplete", None),
            ("supported", "discrete"),
            ("against", "continuous"),
        ):
            sources = {k: {"status": "supported"} for k in temporal.SOURCES}
            sources["seamless"]["status"] = result
            self.assertEqual(temporal.route(sources), route)

    def test_ordered_control_receipt(self):
        # In-memory evidence plumbing, no worlds simulated.
        operator = "ad" * 32
        bank = {
            "operator": operator,
            "perBank": 200,
            "false": 0,
            "recovered": 200,
            "passed": True,
            "selection": {k: {"fixture/8": 200} for k in ("null", "plant")},
        }

        def read(p):
            kind, n = p.stem.split("-")
            return {
                "kind": kind,
                "index": int(n),
                "operator": operator,
                "result": {
                    "unselected": 576,
                    "referenceRows": 1152,
                    "groups": 12,
                    "k": 8,
                    "method": "fixture",
                    "call": kind == "plant",
                },
            }

        def pin(p):
            return hashlib.sha256(p.name.encode()).hexdigest()

        bank["chain"] = hashlib.sha256(
            b"".join(
                bytes.fromhex(pin(Path(f"{kind}-{i:03}.json")))
                for i in range(200)
                for kind in ("null", "plant")
            )
        ).hexdigest()
        with (
            patch.object(temporal.lane, "read", side_effect=read),
            patch.object(temporal.lane, "pin", side_effect=pin),
            patch.object(cones, "verify_grid"),
        ):
            self.assertTrue(temporal.verify_bank(Path("fixture"), bank, check))
            with self.assertRaisesRegex(ValueError, "invalid calibration"):
                temporal.verify_bank(Path("fixture"), dict(bank, recovered=199), check)
            with self.assertRaisesRegex(ValueError, "invalid calibration"):
                temporal.verify_bank(
                    Path("fixture"), dict(bank, chain="ff" * 32), check
                )


if __name__ == "__main__":
    unittest.main()
