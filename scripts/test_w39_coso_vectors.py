"""Regression checks for the original CoSoWELL batches with no saved need vectors."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np

import w39_coso_vectors as recovery


class CosoVectors(unittest.TestCase):
    def test_recover_verify_and_resume_without_reencoding(self):
        with tempfile.TemporaryDirectory() as temp:
            week = Path(temp)
            models = week / "models"
            models.mkdir()
            weights = np.array([[3.0, 5.0], [2.0, 7.0]])
            bias = np.array([1.0, 2.0])
            vectors = np.array([[1.0, 0.0], [0.0, 1.0]])
            ids = np.array(["a", "b"])
            logits = vectors @ weights.T + bias
            with self.assertRaises(ValueError):
                recovery.validate_vectors(vectors, ids[::-1], ids, logits, weights, bias)
            with self.assertRaises(ValueError):
                recovery.validate_vectors(vectors + 1, ids, ids, logits, weights, bias)
            head = models / "tags.npz"
            np.savez(head, weights=weights, bias=bias)
            reg = week / "registration.json"
            recovery.lane.write(reg, {"models": {"tags.npz": recovery.lane.pin(head)}})
            old = week / "jobs/Q37" / recovery.COSO
            (old / "batches").mkdir(parents=True)
            batch = old / "batches/from-000000.npz"
            np.savez(batch, id=ids, tagLogits=logits)
            receipt = old / "done.json"
            recovery.lane.write(receipt, dict(rows=2, registration=recovery.lane.pin(reg),
                                source=recovery.COSO, batches={batch.name: recovery.lane.pin(batch)}))
            rows = [{"id": entry, "text": "synthetic"} for entry in ids.tolist()]
            out = week / "supplement"
            out.mkdir()
            encoder = Mock(return_value=vectors)
            with (patch.object(recovery.fit, "ROOT", week), patch.object(recovery.fit, "MODELS", models),
                  patch.object(recovery, "REG", recovery.lane.pin(reg)),
                  patch.object(recovery, "ORIGINAL", recovery.lane.pin(receipt)),
                  patch.object(recovery, "staged", return_value=rows),
                  patch.object(recovery.fit, "encoder", return_value=encoder) as load):
                result = recovery.run(week, out, recovery.COSO, Mock())
                self.assertEqual(result, recovery.run(week, out, recovery.COSO, Mock()))
                encoder.assert_called_once_with(["synthetic", "synthetic"])
                load.assert_called_once_with("need", 128)
                self.assertEqual(set(result["batches"]), {batch.name})

    def test_contrast_uses_saved_channels_only(self):
        import sys
        import w39_social

        class StopAfterRead(Exception):
            pass

        for card in ("TP97b", "TP97d"):
            with (patch.dict(sys.modules, {"op_cell_contrast": Mock()}),
                  patch.object(w39_social, "frozen", side_effect=StopAfterRead) as read,
                  self.assertRaises(StopAfterRead)):
                w39_social.measure(Path("."), card, None)
            self.assertEqual(read.call_args.args[2], ("ten",))


if __name__ == "__main__":
    unittest.main()
