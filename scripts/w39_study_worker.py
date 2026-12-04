"""Compute one registered CPU result while its parent retains the counted lease and guards."""

import os
import resource
import sys
from pathlib import Path

import word_table_lane as lane
from w39_lock import check


def run(week, card, output):
    block = Path(os.environ["W39_BLOCK_DIR"])
    if output.parent.resolve() != (block / ("card-" + card + "-audit")).resolve():
        raise ValueError("Worker output is outside its registered attempt")
    sys.path.insert(0,str(week / "bundle/ops"))
    if card in ("TP94a","TP94bcde"):
        from w39_waves import measure
    elif card in ("TP94f", "TP94g"):
        from w39_worry_followup import measure
    elif card in ("TP100-events","TP113-TP100-tags-in","TP100-stories","TP110-TP100-agreed",
                  "TP113-TP100-stories-tags-in", "TP110-TP100-stories-agreed"):
        from w39_key_events import measure
    elif card == "TP105-opening-count":
        from w39_opening_count import measure
    elif card in ("TP102c-chat", "TP102c-events", "TP110-TP102c-agreed-chat", "TP110-TP102c-agreed-events",
                  "TP113-TP102c-tags-in-chat", "TP113-TP102c-tags-in-events",
                  "TP113-TP102c-length-chat", "TP113-TP102c-length-events"):
        from w39_anxiety_loss import measure
    elif card == "TP108a-observed":
        from w39_standing_observed import measure
    elif card in ("TP109-waves-scales","TP109-support-balances","TP109-support-items","TP109-wave-event-impact","TP109-wave-concern-items","TP109-coso-social"):
        from w39_atlas import measure
    elif card in ("TP110-TP92c-shuffles","TP113-TP92c-length","TP113-TP92c-study"):
        from w39_episodes import measure
    elif card == "TP106":
        from w39_pride_skill import measure
    elif card == "TP77-isear":
        from w39_isear_agreement import measure
    elif card == "TP107d":
        from w39_transfer import measure
    elif card in ("TP107a","TP107b","TP107c"):
        from w39_taught import measure
    elif card in ("TP97a", "TP97b", "TP97c", "TP97d"):
        from w39_social import measure
    else:
        raise ValueError("Unexpected supervised card")
    result = measure(week, card, lambda:check(week,block))
    check(week,block)
    lane.write(output, {"result": result, "peakGiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024**2})


if __name__ == "__main__":
    run(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))
