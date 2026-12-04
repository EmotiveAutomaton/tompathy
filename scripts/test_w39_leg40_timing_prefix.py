import gzip
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import word_table_lane as lane
from w39_leg40_gpu import Q45_PIN
from w39_leg40_slopes import first_timing


class SignedTimingPrefix(unittest.TestCase):
    def test_exact_roster_including_missing_and_excluding_live_tail(self):
        with tempfile.TemporaryDirectory() as tmp:
            w = Path(tmp)
            q57, job = w / "jobs/Q57", w / "jobs/Q58"
            arm = job / "B-r40_timing"
            q57.mkdir(parents=True)
            arm.mkdir(parents=True)
            ids = list("abcde")
            order = q57 / "order.gz"
            with gzip.open(order, "wt", encoding="utf8") as stream:
                json.dump(ids, stream)
            lane.write(
                q57 / "filler-order.json",
                {
                    "file": order.name,
                    "pin": lane.pin(order),
                    "first": 4,
                    "source": Q45_PIN,
                },
            )
            lane.write(arm / "protocol.json", {})
            protocol = lane.pin(arm / "protocol.json")
            row_bytes = b"".join(
                (
                    json.dumps(
                        {
                            "index": i,
                            "id": ids[i],
                            "binding": protocol,
                            "values": {"timing": v} if v else None,
                        }
                    )
                    + "\n"
                ).encode()
                for i, v in enumerate(("ahead", "landed", "neither", None))
            )
            (arm / "rows.jsonl").write_bytes(row_bytes + b"in-progress tail")
            lane.write(
                job / "roster-prefix.json",
                {
                    "prefixBytes": len(row_bytes),
                    "prefixPin": hashlib.sha256(row_bytes).hexdigest(),
                    "protocolPin": protocol,
                    "rows": 4,
                    "valid": 3,
                },
            )
            result, _ = first_timing(w, ids[:4], lambda: None)
            np.testing.assert_equal(result, [1, -1, 0, np.nan])
            with self.assertRaises(ValueError):
                first_timing(w, ids[:4][::-1], lambda: None)
            (arm / "rows.jsonl").write_bytes(row_bytes.replace(b"ahead", b"landed"))
            with self.assertRaises(ValueError):
                first_timing(w, ids[:4], lambda: None)


if __name__ == "__main__":
    unittest.main()
