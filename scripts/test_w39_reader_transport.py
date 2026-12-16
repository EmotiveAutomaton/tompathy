"""Transport limits do not alter research payloads or replay calls."""
import unittest
from pathlib import Path
from unittest.mock import patch

from w39_rate import lane, request_for


class ReaderTransportTests(unittest.TestCase):
    def test_cold_start_wait_before_loading(self):
        from w39_gpu import cold_start_ready

        root = Path("blocks/104/workstation_gpu")
        with patch("w39_gpu.subprocess.check_output", side_effect=["7116\n", "7787\n"]) as gpu, \
                patch("w39_gpu.lane.write") as record:
            self.assertTrue(cold_start_ready(root, "G58"))
            self.assertTrue(cold_start_ready(root.parent / "spark_gpu", "Q85"))
            self.assertFalse(cold_start_ready(root, "G59"))
            self.assertTrue(cold_start_ready(root, "G60"))
            self.assertEqual(gpu.call_count, 2)
            self.assertEqual([call.args[1]["admitted"] for call in record.call_args_list],
                             [False, True])

    def test_scope_and_exact_payload(self):
        for job in ("G64", "G65", "G60"):
            with self.subTest(job=job), patch.object(lane.core, "guarded_request") as request:
                payload = {"prompt": "fixture", "options": {"num_predict": 256}}
                guard = object()
                request_for(Path("jobs") / job / "W-arm", "W", payload, guard)
                request.assert_called_once_with("generate", payload, guard, 600)
                self.assertIs(request.call_args.args[1], payload)

    def test_first_five_thousand_battle_arms_are_nested(self):
        for arm in ("W-r42_finished", "W-r42_learn"):
            with patch.object(lane.core, "guarded_request") as request:
                request_for(Path("jobs/G59/to-5000") / arm, "W", {}, None)
                request.assert_called_once_with("generate", {}, None, 600)
        with patch.object(lane.core, "guarded_generate") as default:
            request_for(Path("jobs/G59/to-20000/W-r42_finished"), "W", {}, None)
            default.assert_called_once_with({}, None)

    def test_other_arms_keep_their_original_limit(self):
        for job, role in (("Q85", "B"), ("G58", "W"), ("G64", "B"), ("G640", "W")):
            with self.subTest(job=job), patch.object(lane.core, "guarded_generate") as default:
                guard = object()
                request_for(Path("jobs") / job / "test-arm", role, {}, guard)
                default.assert_called_once_with({}, guard)

    def test_no_client_replay_after_timeout(self):
        with patch.object(lane.core, "guarded_request", side_effect=RuntimeError("timeout")) as req:
            with self.assertRaisesRegex(RuntimeError, "timeout"):
                request_for(Path("jobs/G65/W-arm"), "W", {}, object())
            self.assertEqual(req.call_count, 1)

