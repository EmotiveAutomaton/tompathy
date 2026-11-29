import hashlib
import json

import day_after_q30 as handoff
import pytest
from day_archive_audit import story_coverage


def test_marker_change_holds_filler(tmp_path, monkeypatch):
    paths = (tmp_path / "priority.pending", tmp_path / "YIELD")
    for path in paths:
        path.write_bytes(b"reserved")
    cfg = {
        "markers": [
            {
                "inode": p.stat().st_ino,
                "mtimeNs": p.stat().st_mtime_ns,
                "sha256": handoff.sha(p),
            }
            for p in paths
        ]
    }
    monkeypatch.setattr(handoff, "MARKERS", paths)
    handoff.validate_markers(cfg)
    paths[1].write_bytes(b"new reservation")
    with pytest.raises(ValueError, match="marker ownership"):
        handoff.validate_markers(cfg)
    assert all(p.is_file() for p in paths)


def test_q30_audit_checks_both_reader_arms(tmp_path):
    result = {
        "stories": 2779,
        "sentences": 49395,
        "writers": 2662,
        "frozen": {"rows": 49395},
        "combinedFirst100": {"projectedHours": 6.2},
    }
    for key, n in (("loss", 2779), ("sentence", 49395)):
        folder = tmp_path / key
        folder.mkdir()
        protocol = folder / "protocol.json"
        protocol.write_text('{"inputPin":"sample"}')
        summary = {
            "rows": n,
            "valid": n - 1,
            "seconds": 150,
            "inputPin": "sample",
            "protocolPin": hashlib.sha256(protocol.read_bytes()).hexdigest(),
        }
        (folder / "complete.json").write_text(json.dumps(summary))
        result[key] = summary
    report = story_coverage(tmp_path, {"result": result})
    assert report["readerArms"]["sentence"]["valid"] == 49394
    result["loss"]["valid"] = 9000
    with pytest.raises(ValueError, match="Incomplete Q30"):
        story_coverage(tmp_path, {"result": result})
