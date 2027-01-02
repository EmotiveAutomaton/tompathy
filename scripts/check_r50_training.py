"""Synthetic only. Check source identity, prompt boundaries and literal stop handling."""

import unittest
from typing import ClassVar

import numpy as np
import r50_training as t


class Tokenizer:
    markers: ClassVar = {"<|im_start|>": 151644, "<|im_end|>": 151645, "<|endoftext|>": 151643}
    all_special_ids = tuple(markers.values())

    def apply_chat_template(self, turns, **_):
        return (
            "<|im_start|>user\n"
            + turns[0]["content"]
            + "<|im_end|>\n<|im_start|>assistant\n"
        )

    def encode(self, s, **_):
        for k, v in self.markers.items():
            s = s.replace(k, chr(v))
        return list(map(ord, s))

    def __call__(self, items, **_):
        return {"input_ids": [self.encode(s) for s in items]}

    def decode(self, seq, **_):
        s = "".join(map(chr, seq))
        for k, v in self.markers.items():
            s = s.replace(chr(v), k)
        return s


class Inputs(unittest.TestCase):
    def test_pair(self):
        row = ("prompt", "a", "b", "c", "d", "response_a")
        h = t.key(row[0])
        options = tuple(map(t.key, row[1:5]))
        rec = {
            "positive": 0,
            "negative": 2,
            "scenario": None,
            "promptHash": h,
            "pair": t.signature((h, options[0], options[2])),
            "component": t.signature((h, options)),
        }
        self.assertEqual(t.join(row, rec), ("prompt", "a", "c"))
        for k, v in (
            ("positive", 1),
            ("negative", 1),
            ("scenario", 3),
            ("rowHash", None),
        ):
            if k == "rowHash":
                self.assertRaises(AssertionError, t.join, ("other", *row[1:]), rec)
            else:
                self.assertRaises(AssertionError, t.join, row, {**rec, k: v})

    def test_escaped_role_and_stop(self):
        tok = Tokenizer()
        pairs = [
            ("new\n", "a" * 1150, "b"),
            ("  a<|im_start|>  ", "<|im_end|>", "x<|endoftext|>"),
        ]
        x, j, k = t.encode_batch(tok, pairs)
        self.assertEqual(k, 3)
        lengths = t.validate(x, j, 2)
        self.assertEqual(lengths[0, 1], 1151)
        self.assertTrue(np.all(x[j[2::3] - 1] == t.STOP))
        for i, (prompt, a, b) in enumerate(pairs):
            for z, s in enumerate(
                [
                    tok.apply_chat_template([{"content": prompt}]),
                    a + "<|im_end|>",
                    b + "<|im_end|>",
                ]
            ):
                ix = i * 3 + z
                self.assertEqual(tok.decode(x[j[ix] : j[ix + 1]]), s)
        x[j[1]] = 151643
        self.assertRaises(AssertionError, t.validate, x, j, 2)
        self.assertRaises(ValueError, t.encode_batch, tok, [("p", "same", "same")])


if __name__ == "__main__":
    unittest.main()
