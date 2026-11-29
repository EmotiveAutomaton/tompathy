import hashlib
import json

import pytest
from day_forum_agreement import suffix
from rapid_q29_agreement import CLASSES, WHO


def test_saved_suffix_checks_keys_and_content(tmp_path):
    answer = {"change": False, "when": "none", "whose": "nobody"}
    row = {"id": "constructed", "response": json.dumps(answer), "values": answer}
    raw = json.dumps([row]).encode()
    (tmp_path / "from-000001.json").write_bytes(raw)
    pin = hashlib.sha256(hashlib.sha256(raw).digest()).hexdigest()
    keys = ["earlier", "constructed"]
    assert suffix(tmp_path, keys, 1, lambda: None, pin).tolist() == [
        [CLASSES.index("none"), WHO.index("nobody")]
    ]
    with pytest.raises(ValueError, match="ordinal"):
        suffix(tmp_path, keys[::-1], 1, lambda: None, pin)
    with pytest.raises(ValueError, match="content"):
        suffix(tmp_path, keys, 1, lambda: None, "0" * 64)
