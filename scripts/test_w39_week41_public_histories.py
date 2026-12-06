"""Exercise the date and author rules without loading a source corpus."""

import json
import unittest

from w39_week41_public_histories import metadata


def read_rows(records, slug):
    return metadata(map(json.dumps, records), slug, lambda x: x, lambda: None)


class PublicHistoryTests(unittest.TestCase):
    def setUp(self):
        self.row = {
            "id": "a",
            "user": "Writer",
            "text": "Test.",
            "timestamp": 1_100_000_000,
        }

    def test_dated_rows_and_source_identifiers(self):
        roster, counts = read_rows([self.row], "forum")
        self.assertEqual(roster["a"], ("writer", 1_100_000_000))
        self.assertEqual(counts, {})
        alternate = {**self.row, "timestamp": "1.100000000E09"}
        roster, _ = read_rows([alternate], "talk")
        self.assertEqual(roster["a"], ("Writer", 1_100_000_000))

    def test_unknown_date_text_or_user_counts_once(self):
        rows = [
            {**self.row, "id": "a", "timestamp": "-1.0"},
            {**self.row, "id": "b", "user": "[deleted]", "timestamp": None},
            {**self.row, "id": "c", "text": "[removed]", "timestamp": 0},
            {**self.row, "id": "d", "user": "DeltaBot"},
        ]
        roster, counts = read_rows(rows, "forum")
        self.assertEqual(set(roster.values()), {None})
        self.assertEqual(
            counts, {"missingDate": 1, "missingText": 1, "missingPersonOrKnownBot": 2}
        )

    def test_bad_date_and_duplicate_key_are_rejected(self):
        with self.assertRaises(ValueError):
            read_rows([{**self.row, "timestamp": "NaN"}], "talk")
        with self.assertRaises(ValueError):
            read_rows([self.row, self.row], "forum")


if __name__ == "__main__":
    unittest.main()
