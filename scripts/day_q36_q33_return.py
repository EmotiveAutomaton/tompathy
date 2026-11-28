"""Public coverage from the verified Q36 private transfer and Q33 in-place audit."""

from pathlib import Path

from rapid_head_check import bound, read
from rapid_land import PUBLIC, put

DAY = Path(".local/day-20261128")
Q33 = "3f969483be34421e9ce2a0a03f9daf48dfb5e855a958bcce47c03fa936b026c4"
Q36 = "ed8beac51a05f5dfe26f4e64114ffb6173b2c1e1cfc2d858f0a537bc8c5e760b"


def publish():
    t = read(DAY / "Q36-transfer.json")
    src = Path(t["mirror"])
    receipt = read(bound(src / "receipt.json", Q36))
    if not (
        t["nativeExited"]
        and t["ownedFlockReleased"]
        and t["sourceReceiptPin"] == Q36
        and t["owner"] == receipt["owner"] == t["release"]["owner"]
        and t["release"]["exitCode"] == 0
        and read(src / "complete.json") == {"sourceReceiptPin": Q36}
    ):
        raise ValueError("Missing Q36 verified return")
    arms = {}
    for a, n in (("C", 1500), ("need2", 1000), ("need3", 1000)):
        terminal = receipt["result"][a]
        if (
            terminal
            != read(
                bound(
                    src / a / "complete.json",
                    receipt["artifacts"][a + "/complete.json"],
                )
            )
            or terminal["rows"] != n
        ):
            raise ValueError("Changed Q36 subpanel")
        arms[a] = {
            k: terminal[k]
            for k in ("rows", "valid", "seconds", "inputPin", "protocolPin")
        }
    put(
        PUBLIC / "readers-q36-need-coverage-2026-11.json",
        {
            "job": "Q36",
            "sourceReceiptPin": Q36,
            "verifiedFiles": t["files"],
            "panels": arms,
            "limit": "Format coverage only. Field agreement requires pairing Q35 and Q36.",
        },
    )
    v = read(DAY / "Q33-completion-20261128.json")
    if (
        v["sourceReceiptPin"] != Q33
        or v["owner"]["job"] != "Q33"
        or v["owner"] != v["release"]["owner"]
        or v["release"]["exitCode"] != 0
        or not all(
            v["release"][k]
            for k in ("nativeExited", "childWaited", "sharedLeaseReacquired")
        )
        or v["sourceArchivePin"]
        != "9995d3b885338e9332496193a0b7b01453174c2d6008ec88634ad7cb884f8f41"
        or v["coverage"]["rows"] != 391294
    ):
        raise ValueError("Missing Q33 in-place audit")
    put(
        PUBLIC / "readers-q33-wiki-coverage-2026-11.json",
        {
            "job": "Q33",
            "sourceReceiptPin": Q33,
            "sourceArchivePin": v["sourceArchivePin"],
            "verifiedFiles": v["files"],
            "coverage": v["coverage"],
            "first1000": v["first1000"],
            "source": "ConvoKit Wikipedia Talk Pages, CC BY-SA 4.0",
            "limit": "Scoring coverage only. Blank messages have no interpretation as expressed anger. The TP79 comparison remains separate.",
        },
    )


if __name__ == "__main__":
    publish()
