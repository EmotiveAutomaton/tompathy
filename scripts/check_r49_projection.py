"""Constructed checks for W handoffs, pairing, conditional targets and offline replay."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import r49_projection as projection
import r49_stage as stage
import r49_student as student
from scipy.special import softmax


def check(**_):
    pass


def fake_root(tmp):
    root = Path(tmp) / "local" / "r49" / "dec30a"
    (root / "results").mkdir(parents=True)
    (root.parents[1] / "bench").mkdir()
    (root / "registration.json").write_text(
        json.dumps(
            {
                "units": [
                    stage.UNIT,
                    "TP287-extract",
                    "TP287-infoloss-audit",
                    "TP287-ext-formants",
                    "TP287-swap-cal",
                ]
            }
        )
    )
    return root


def write(p, v):
    p.write_text(json.dumps(v), encoding="utf8")


def sign(root, unit, result):
    name = "fixture"
    b = root / name
    b.mkdir()
    raw = {"native": {"pid": 123, "created_ticks": 456}}
    plan = {
        "identity": "r49/dec30a",
        "units": [unit],
        "block": name,
        "owner": raw["native"],
        "registration": stage.pin(root / "registration.json"),
    }
    write(b / "plan.json", plan)
    write(b / "owner.json", raw)
    write(b / "released.json", raw)
    record = {
        "identity": plan["identity"],
        "owner": plan["owner"],
        "block": name,
        "unit": unit,
        "plan": stage.pin(b / "plan.json"),
        "result": result,
    }
    path = stage.result_path(root, unit)
    write(path, record)
    write(
        root / (name + "-verified.json"),
        {
            "block": name,
            "nativeExited": True,
            "ok": True,
            "plan": plan,
            "released": raw,
            "results": {unit: [record, stage.pin(path)]},
        },
    )


class Admission(unittest.TestCase):
    def test_boundaries_lease_and_completion(self):
        with TemporaryDirectory() as tmp:
            root = fake_root(tmp)
            args = ["TP287-swap-cal"]
            with self.assertRaises(FileNotFoundError):
                stage.prepare(root, args)
            sign(root, "TP287-extract", {"complete": True})
            hold = root.parents[1] / "bench/two-day-scoring.lock"
            hold.touch()
            with self.assertRaisesRegex(RuntimeError, "occupied"):
                stage.prepare(root, args)
            hold.unlink()
            # An independent peer can remain occupied while a W prerequisite is released.
            (root / "peer-busy").touch()
            self.assertEqual(stage.prepare(root, args), (args, None))
            stage.result_path(root, args[0]).touch()
            with self.assertRaises(FileExistsError):
                stage.prepare(root, args)

    def test_no_release_no_work(self):
        with TemporaryDirectory() as tmp:
            root = fake_root(tmp)
            sign(root, "TP287-extract", {"complete": True})
            write(
                root / "fixture/released.json",
                {"native": {"pid": 123, "created_ticks": 789}},
            )
            with self.assertRaises(ValueError):
                stage.prepare(root, ["TP287-swap-cal"])

    def test_unavailable_outcome_and_partner_are_distinct(self):
        with TemporaryDirectory() as tmp:
            root = fake_root(tmp)
            sign(root, "TP287-swap-cal", {"passed": False})
            offline = ["TP287-infoloss-audit", "TP287-ext-formants"]
            self.assertEqual(stage.prepare(root, offline), (offline, None))
            with self.assertRaises(ValueError):
                stage.prepare(root, offline[::-1])
            with self.assertRaises(FileNotFoundError):
                stage.prepare(root, [stage.UNIT])

    def test_project_only_on_eligible_signed_support(self):
        for status, target in (
            ("supported", "discrete"),
            ("against", "continuous"),
            ("inconclusive", None),
            ("incomplete", None),
        ):
            with TemporaryDirectory() as tmp:
                root = fake_root(tmp)
                sign(
                    root,
                    stage.UNIT,
                    {
                        "phase": "support",
                        "partial": target is not None,
                        "bank": {"passed": True},
                        "empirical": True,
                        "distilled": False,
                        "sources": {"seamless": {"status": status}},
                        "eligibleTarget": target,
                    },
                )
                args = [stage.UNIT, stage.PHASE]
                parent = stage.result_path(root, stage.UNIT)
                before = stage.pin(parent)
                with self.assertRaises(FileExistsError):
                    stage.prepare(root, args[:1])
                if target is None:
                    with self.assertRaises(ValueError):
                        stage.prepare(root, args)
                else:
                    self.assertEqual(
                        stage.prepare(root, args), ([stage.UNIT], stage.PHASE)
                    )
                    dest = stage.result_path(root, *args)
                    dest.parent.mkdir()
                    dest.touch()
                    with self.assertRaises(FileExistsError):
                        stage.prepare(root, args)
                self.assertEqual(stage.pin(parent), before)
        for args in (
            [stage.PHASE],
            ["TP287-extract", stage.PHASE],
            [stage.UNIT, stage.UNIT],
        ):
            with self.assertRaises(ValueError):
                stage.split_request(args)

    def test_failed_bank_stops_before_reads(self):
        plan = {"phase": stage.PHASE, "units": [stage.UNIT]}
        with (
            patch.object(projection.temporal, "worker", return_value=(None, plan)),
            patch.object(
                projection.temporal, "verified_target", side_effect=ValueError("held")
            ),
            patch.object(projection, "encoder") as encode,
            patch.object(projection, "clauses") as read,
            self.assertRaisesRegex(ValueError, "held"),
        ):
            projection.run(None, None, check)
        read.assert_not_called()
        encode.assert_not_called()


class Alignment(unittest.TestCase):
    def test_quarter_seconds_without_partner_selection(self):
        rows = [
            (0, 0.5, "a"),
            (0.25, 0.85, "b"),
            (0.26, 0.74, "c"),
            (1, 2, "d"),
            (0, 1, " "),
        ]
        body = "\n".join(
            json.dumps({"start": a, "end": b, "transcript": t}) for a, b, t in rows
        )
        pieces = list(student.segments(body.encode(), 17000))
        self.assertEqual([k for k, _ in pieces], ["used", "used", "short", "pastEnd"])
        coords = np.array([i[:3] for _, i in pieces if i])
        np.testing.assert_array_equal(coords, [[0, 0, 2], [1, 1, 3]])
        ticks, index = student.clocks(coords)
        np.testing.assert_array_equal(ticks, [0, 1, 2])
        np.testing.assert_array_equal(index, [[0, 1], [1, 2]])

    def test_different_routes_and_temperature(self):
        model = {
            "center": np.zeros(3),
            "matrix": np.eye(3),
            "directions": np.eye(3),
            "mu": np.array([0, 1, 1]),
            "scale": np.ones(3),
        }
        x = np.array([[4.0, 1, 2], [2, 3, 6]])
        intervals = [np.array([0, 1])]
        np.testing.assert_allclose(
            student.targets(model, x, intervals, "continuous"), x.mean(0, keepdims=True)
        )
        truth = softmax((x - model["mu"]) / 1.5, axis=1).mean(0)
        head = student.targets(model, x, intervals, "discrete")
        np.testing.assert_allclose(head[0], truth)
        self.assertFalse(np.allclose(truth, softmax((x - model["mu"]).mean(0) / 1.5)))
        with self.assertRaises(ValueError):
            student.targets(model, x, intervals, None)

    def test_no_acoustic_tuning_or_group_crossover(self):
        points = np.column_stack(
            [np.arange(5), np.zeros(5, int), np.arange(5), -np.ones(5, int)]
        )
        assigned = {k: (k, k) for k in range(5)}
        keys = {"0-None-test": [0], "0-None-tune": [1], "0-None-fit": [2, 3, 4]}
        projection.verify_roles(points, keys, assigned, 0)
        keys["0-None-tune"] = [0, 1]
        with self.assertRaisesRegex(ValueError, "leakage"):
            projection.verify_roles(points, keys, assigned, 0)


class Head(unittest.TestCase):
    @staticmethod
    def arrays():
        rng = np.random.default_rng(10388)
        g = np.repeat(np.arange(12), np.arange(3, 15))
        x = rng.normal(size=(len(g), 8))
        raw = x @ rng.normal(size=(8, 4)) / 4
        return x, g, raw

    def test_analytic_kl_gradient_and_uneven_groups(self):
        x, g, raw = self.arrays()
        y = softmax(raw, axis=1)
        w = student.components(g)
        np.testing.assert_allclose(np.bincount(g, weights=w), 1 / 12)
        z = x - w @ x
        theta = np.linspace(-0.3, 0.5, 36)
        _, gradient = student.objective(theta, z, y, w)
        for i, e in enumerate(np.eye(len(theta)) * 1e-6):
            a, b = [student.objective(p, z, y, w)[0] for p in (theta + e, theta - e)]
            self.assertAlmostEqual(gradient[i], (a - b) / 2e-6, places=7)

    def test_no_held_target_in_fit_and_no_mixed_folds(self):
        x, g, raw = self.arrays()
        folds = g % 5
        for kind, y in (("continuous", raw), ("discrete", softmax(raw, axis=1))):
            a = student.fold_model(x, y, g, folds, 0, kind, check)
            changed = y.copy()
            changed[folds == 0] = changed[folds == 0, ::-1]
            b = student.fold_model(x, changed, g, folds, 0, kind, check)
            for key in ("head", "coef", "constant"):
                np.testing.assert_array_equal(a[key], b[key])
            a["head"][0, 0] += 0.01
            with self.assertRaisesRegex(ValueError, "forecast mismatch"):
                student.replay(a, x, y, g, folds, 0, kind)
        folds[0] = 1
        with self.assertRaisesRegex(ValueError, "component"):
            student.fold_model(x, raw, g, folds, 0, "continuous", check)

    def test_release_cache_replay_and_no_refit(self):
        x, g, raw = self.arrays()
        for kind in student.ROUTES:
            with TemporaryDirectory() as tmp:
                joined = {"component": g, "fold": g % 5, "features": x}
                for f in range(5):
                    yy = np.column_stack([raw, raw[:, :f]])
                    joined[f"target{f}"] = (
                        softmax(yy, axis=1) if kind == "discrete" else yy
                    )
                args = (Path(tmp), "fixture", joined, kind, check, check)
                before = projection.evaluate(*args)
                self.assertEqual(len(before["fits"]), 5)
                self.assertEqual(before["comparison"]["components"], 12)
                self.assertGreater(before["comparison"]["gain"], 0)
                json.dumps(before, allow_nan=False)
                with patch.object(student, "fit", side_effect=AssertionError("refit")):
                    self.assertEqual(
                        before, projection.evaluate(*args, replay_only=True)
                    )
                    (Path(tmp) / "head-1.npz").unlink()
                    with self.assertRaisesRegex(ValueError, "refit forbidden"):
                        projection.evaluate(*args, replay_only=True)

    def test_released_projection_replay_is_read_only(self):
        with TemporaryDirectory() as tmp:
            root = fake_root(tmp)
            acoustic = root / "temporal" / "fixture" / "seamless"
            acoustic.mkdir(parents=True)
            target = root / "projection" / "cache"
            target.mkdir(parents=True)
            g = np.arange(27)
            folds = g % 5
            points = np.column_stack([g, 0 * g, g, -np.ones_like(g)])
            np.savez(
                acoustic / "keys.npz",
                points=points,
                **{f"{j}-None-test": np.flatnonzero(folds == j) for j in range(5)},
            )
            support = {
                "binding": "fixture",
                "empirical": True,
                "bank": {"passed": True},
                "eligibleTarget": "continuous",
                "sources": {
                    k: {
                        "status": "against",
                        "addresses": stage.pin(acoustic / "keys.npz"),
                    }
                    for k in projection.temporal.SOURCES
                },
            }
            source = stage.result_path(root, stage.UNIT)
            write(source, support)
            rng = np.random.default_rng(412)
            data = {
                "features": rng.normal(size=(27, 8)),
                "counts": g + 3,
                "component": g,
                "fold": folds,
            }
            for j in range(5):
                data[f"target{j}"] = rng.normal(size=(27, 6))
            pins = {}
            for i in range(27):
                p = target / f"side-{i:04}.npz"
                np.savez(
                    p,
                    **{
                        k: v[i] if k in ("component", "fold") else v[i : i + 1]
                        for k, v in data.items()
                    },
                )
                pins[str(i)] = stage.pin(p)
            link = projection.temporal.digest(["cache", pins])
            write(
                target / "manifest.json",
                {"binding": "cache", "files": pins, "headBinding": link},
            )
            receipt = projection.evaluate(
                target, link, data, "continuous", check, check
            )
            receipt.update(
                support=stage.pin(source),
                protocol=projection.PROTOCOL,
                encoder=projection.WEIGHT,
                intake=projection.INTAKE,
                positions=512,
                phase=stage.PHASE,
                distilled=True,
                route="continuous",
                liveQualified=False,
                partnerClaim=False,
                primaryClaim=False,
                binding="cache",
                manifest=stage.pin(target / "manifest.json"),
                usedSides=27,
                counts={"used": 27},
                over256=0,
                truncated=0,
            )
            with (
                patch.object(
                    stage,
                    "verified",
                    side_effect=lambda root, u, p=None: receipt if p else support,
                ),
                patch.object(
                    student, "fit", side_effect=AssertionError("unexpected fit")
                ),
                patch.object(
                    projection, "encoder", side_effect=AssertionError("model loaded")
                ),
            ):
                self.assertEqual(receipt, projection.verify_result(root, check))
                (target / "side-0001.npz").write_bytes(b"corrupt fixture")
                with self.assertRaisesRegex(ValueError, "changed text cache"):
                    projection.verify_result(root, check)

    def test_paired_gain_weights_components(self):
        group = np.array([0, 0, 0, 1])
        pairs = np.array([[1.0, 0], [1.0, 0], [1.0, 0], [0, 1.0]])
        item = student.paired_summary(pairs, group)
        self.assertAlmostEqual(item["gain"], 0)
        self.assertEqual(item["resamples"], 2000)


if __name__ == "__main__":
    unittest.main()
