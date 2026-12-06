import unittest

from w39_week41_paired import verify_reason_manifests


class ReasonManifestTests(unittest.TestCase):
    def setUp(self):
        self.staged = {"fields": ["id", "text"], "rows": 6180, "pin": "a" * 64}
        self.source = "b" * 64
        self.original = {**self.staged, "source": self.source}

    def test_both_original_and_compact_representations_bind(self):
        for manifest in (self.staged, self.original):
            verify_reason_manifests(self.original, manifest, self.source)

    def test_disagreeing_source_is_rejected_even_with_identical_payload(self):
        with self.assertRaises(ValueError):
            verify_reason_manifests(
                self.original, {**self.staged, "source": "c" * 64}, self.source
            )

    def test_changed_payload_or_count_or_schema_is_rejected(self):
        for change in ({"pin": "c" * 64}, {"rows": 6179}, {"fields": ["text", "id"]}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify_reason_manifests(
                    self.original, {**self.staged, **change}, self.source
                )
