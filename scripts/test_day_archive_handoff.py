import hashlib
import json

import day_after_q30 as handoff
import pytest
from day_archive_audit import story_coverage
from day_q30_coverage import REG, aggregate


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


def test_q30_public_coverage_requires_release_and_drops_private_fields():
    owner = {"registration": REG, "pid": 123}
    release = {
        "owner": owner,
        "exitCode": 0,
        "nativeExited": True,
        "childWaited": True,
        "sharedLeaseReacquired": True,
    }
    arms = {
        key: {
            "rows": n,
            "valid": n - 1,
            "inputPin": "i",
            "protocolPin": "p",
            "seconds": 120,
            "private": "omit",
        }
        for key, n in (("loss", 2779), ("sentence", 49395))
    }
    first = {
        "job": "Q30",
        "arm": "frozen",
        "rows": 100,
        "total": 49395,
        "seconds": 2,
        "projectedHours": 0.28,
        "private": "omit",
    }
    audit = {
        "job": "Q30",
        "owner": owner,
        "release": release,
        "files": 22,
        "stories": 2779,
        "sentences": 49395,
        "writers": 2662,
        "readerArms": arms,
        "sourceReceiptPin": "r",
        "sourceArchivePin": "s",
        "coverage": {
            "rows": 49395,
            "seconds": 980,
            "orderedPin": "o",
            "first100": first,
        },
        "combinedFirst100": {
            "projectedHours": 6.2,
            "packetHours": 9.9,
            "overThreeTimes": False,
            "private": "omit",
        },
    }
    plan = {"q30": owner, "storyPin": "s"}
    out = aggregate(plan, audit)
    assert out["readerArms"]["loss"]["valid"] == 2778
    assert out["sourceReceiptPin"] == "r"
    assert "omit" not in json.dumps(out)
    arms["sentence"]["seconds"] = float("nan")
    with pytest.raises(ValueError, match="reader-arm"):
        aggregate(plan, audit)
    release["nativeExited"] = False
    with pytest.raises(ValueError, match="release"):
        aggregate(plan, audit)
