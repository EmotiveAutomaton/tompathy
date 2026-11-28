"""Ensure the two archive adapters retain only eligible inputs and opaque joins."""

import csv
import json
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from day_archive_jobs import stories, wiki_rows


def test_recalled_only_and_stable_sentence_joins(tmp_path):
    path = tmp_path / "stories.csv"
    fields = ["memType", "AssignmentId", "WorkerId", "story", "openness"]

    def fixture(kind):
        with path.open("w", encoding="utf8", newline="") as f:
            w = csv.writer(f)
            w.writerow(fields)
            w.writerows(
                [
                    ["recalled", "a", "w", "Sentence A|Sentence B", 0.25],
                    [kind, "b", "w", "Sentence C", -0.25],
                ]
            )

    fixture("recalled")
    full, parts, n = stories(path, b"example", lambda t: t.split("|"))
    assert n == 1 and full[0]["writer"] == full[1]["writer"] and len(parts) == 3
    assert [s["story"] for s in parts] == [full[0]["id"], full[0]["id"], full[1]["id"]]
    assert [s["position"] for s in parts] == [0, 1, 0]
    assert len({p["id"] for p in parts}) == 3
    fixture("imagined")
    with pytest.raises(ValueError, match="ineligible"):
        stories(path, b"example", lambda t: t.split("|"))


def test_message_flag_reply_identity_and_empty_text(tmp_path):
    path = tmp_path / "wiki.zip"

    def utterance(ident, parent, body, admin):
        return {
            "id": ident,
            "root": "thread",
            "text": body,
            "user": "writer",
            "reply-to": parent,
            "meta": {"is-admin": admin},
            "timestamp": "unused",
        }

    with zipfile.ZipFile(path, "w") as z:
        z.writestr(
            "wiki-corpus/speakers.json",
            json.dumps({"writer": {"edit-count": "-1", "is-admin": True}}),
        )
        z.writestr(
            "wiki-corpus/utterances.jsonl",
            "\n".join(
                json.dumps(r)
                for r in [utterance("a", None, "hello", False), utterance("b", "a", "", True)]
            ),
        )
    a, b = wiki_rows(path, b"example")
    assert a["id"] == b["reply"] and a["conversation"] == b["conversation"]
    assert a["speaker"] == b["speaker"] and a["speaker"] != "writer"
    assert not a["admin"] and b["admin"] and b["blank"] and b["edits"] == -1
    assert a["reply"] == "" and next(wiki_rows(path, b"other"))["speaker"] != a["speaker"]
