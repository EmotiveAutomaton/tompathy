import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from w39_week42_worlds import Worlds, encode


class Checkpoints(unittest.TestCase):
    def test_interrupt_resume_and_refuse_changed_input(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)
            worlds = Worlds(path, {"source": "a"})
            jobs = [(0, 0), (0, 1)]

            def one(job):
                return (*job, {"adds": {"est": 0.456789012345678}, "v": "met"})

            def fail(job):
                if job == jobs[1]:
                    raise InterruptedError
                return one(job)

            with self.assertRaises(InterruptedError):
                worlds.map(fail, jobs, 4)
            self.assertEqual(json.loads((path / "progress.json").read_bytes())["rows"], 1)
            calls = []
            values = worlds.map(lambda j: calls.append(j) or one(j), jobs, 4)
            self.assertEqual(calls, jobs[1:])
            self.assertEqual(encode(values), encode(list(map(one, jobs))))
            for other, sequence in [(Worlds(path, {"source": "b"}), jobs), (worlds, jobs[::-1])]:
                with self.assertRaises(ValueError):
                    other.map(one, sequence, 4)
            corrupted = path / "worlds/00000.json"
            data = json.loads(corrupted.read_bytes())
            data["result"][2]["adds"]["est"] = 1
            corrupted.write_bytes(encode(data))
            with self.assertRaises(ValueError):
                worlds.map(one, jobs, 4)


if __name__ == "__main__":
    unittest.main()
