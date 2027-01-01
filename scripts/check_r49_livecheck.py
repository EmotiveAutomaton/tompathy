"""Exercise verification faults in memory. No real stream, study data or benchmark."""

import base64
import copy
import json
import unittest

import numpy as np
import r49_livecheck as verify
from fastapi import FastAPI, Request, Response
from fastapi.testclient import TestClient
from tompathy_engine.serve.r45_endpoint import decode

READER = "fe" * 32


def event(j, voice, updated):
    return {
        "kind": "TP287 research",
        "endMs": 250 * (j + 1),
        "reader": READER,
        "route": "continuous",
        "voice": [voice] * 6,
        "text": [0.01] * 6 if updated else None,
        "textUpdated": updated,
        "polar": [[0.5, 0.0]] * 6,
        "needs": {"Competence": 0.02},
        "countermove": "Check the constraints.",
    }


def app(fault=None):
    stub = FastAPI()

    @stub.post(verify.PATH)
    async def fixture(request: Request):
        _, offset, _, batch = decode(await request.json())
        result = b""
        for j, (samples, _, words) in enumerate(batch):
            amplitude = float(np.max(np.abs(samples)))
            if fault == "constant":
                amplitude = 0.0
            item = event(offset // 250 + j, amplitude, bool(words))
            if (
                fault == "lookahead"
                and len(batch) > 1
                and batch[-1][2] == ["reconsider"]
            ):
                item["countermove"] = "Different prompt"
            if fault == "drop":
                continue
            result += verify.PREFIX + json.dumps(item).encode() + b"\n\n"
        return Response(result, media_type="text/event-stream")

    return stub


def constructed(fault, fmt):
    size = 4000 * (4 if fmt == "f32le" else 2)
    frames = [
        {
            "pcm": base64.b64encode(bytes(size)).decode(),
            "words": [{"endMs": (j + 1) * 250, "word": "example"}] if j % 2 else [],
        }
        for j in range(6)
    ]
    original = copy.deepcopy(frames)
    with TestClient(app(fault), base_url="http://127.0.0.1") as client:
        evidence = verify.replay(
            client, fmt, frames, 3, READER, "continuous", 6, lambda: None
        )
    assert original == frames
    return evidence


class LiveVerification(unittest.TestCase):
    def test_fixture_validates_both_encodings(self):
        for fmt in ("s16le", "f32le"):
            evidence = constructed(None, fmt)
            self.assertEqual(evidence["ns"].shape, (6,))
            self.assertEqual(evidence["words"].sum(), 3)
            np.testing.assert_array_equal(evidence["errors"], np.zeros(3))

    def test_future_changes_prompt(self):
        with self.assertRaisesRegex(ValueError, "noncausal"):
            constructed("lookahead", "s16le")

    def test_unresponsive_voice_or_dropped_frame(self):
        for case, message in (("constant", "no response"), ("drop", "incomplete")):
            with self.assertRaisesRegex(ValueError, message):
                constructed(case, "f32le")

    def test_no_legacy_or_unsigned_result(self):
        for field, val in (
            ("kind", "research cues only"),
            ("reader", "00" * 32),
            ("endMs", 500),
            ("textUpdated", False),
            ("voice", [float("nan")] * 6),
            ("polar", []),
            ("countermove", ""),
            ("needs", {}),
            ("text", None),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify.validate(
                    {**event(0, 0.0, True), field: val},
                    250,
                    READER,
                    "continuous",
                    6,
                    True,
                )
        with self.assertRaisesRegex(ValueError, "masses"):
            verify.validate(
                {**event(0, 1.0, False), "route": "discrete"},
                250,
                READER,
                "discrete",
                6,
                False,
            )

    def test_exact_tolerance_and_changed_shape(self):
        self.assertEqual(verify.delta([0.0], [1e-12]), verify.TOLERANCE)
        self.assertGreater(verify.delta([0.0], [1.1e-12]), verify.TOLERANCE)
        for a, b in ((False, 0), ([2], [2, 0]), ({"x": [1]}, {"y": [1]})):
            self.assertGreater(verify.delta(a, b), verify.TOLERANCE)

    def test_no_pooled_or_missing_samples(self):
        ns = np.full((391, 20), 50_000_000)
        words = np.zeros_like(ns, bool)
        words[:, 3] = True
        errors = np.zeros((391, 3))
        row = verify.summary(ns, words, errors, "seamless")
        self.assertEqual(row["all"]["atOrOver50"], 7820)
        self.assertEqual(row["all"]["p95Ms"], 50)
        self.assertEqual(row["withWords"]["frames"], 391)
        self.assertNotIn("qualified", row)
        with self.assertRaises(ValueError):
            verify.summary(ns, words, errors, "microphone")
        with self.assertRaises(ValueError):
            verify.summary(ns[:-1], words[:-1], errors[:-1], "seamless")
        errors[1, 2] = 1.1e-12
        with self.assertRaises(ValueError):
            verify.summary(ns, words, errors, "seamless")
        ns = np.full((100, 12), 1_000_000)
        mic = verify.summary(
            ns, np.ones_like(ns, bool), np.zeros((100, 3)), "microphone"
        )
        self.assertEqual(mic["all"]["frames"], 1200)


if __name__ == "__main__":
    unittest.main()
