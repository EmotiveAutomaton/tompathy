"""Keep the resource checks active during long audit fits."""

import importlib
import os
import sys
from pathlib import Path

import word_table_lane as lane
from w39_cpu import guarded_child
from w39_lock import check as check_lock

SOURCES = {
    "TP181-TP68-meter": "w39_week42_blend_meter",
    "TP181-TP68-paired": "w39_week42_blend_meter",
    "TP181-TP68-auc": "w39_week42_blend_plain",
    "TP181-R40-TP117-waves": "w39_week42_waves_topics_audit",
    "TP181-TP51-chat-control-parts": "w39_week42_chat_control_parts",
    "TP181-R40-TP118-support": "w39_week42_need_profiles",
    "TP181-TP55": "w39_week42_anxiety_adjusted",
    "TP181-TP51-chat": "w39_week42_competence_adjusted",
    "TP181-TP50": "w39_week42_standing_words",
    "TP181-TP34-word-lifts": "w39_week42_word_lifts",
    "TP181-TP48-W": "w39_week42_pride_pairs",
    "TP181-TP48-paired": "w39_week42_pride_pairs",
    "TP181-TP39": "w39_week42_repeat_audit",
    "TP181-TP39-disjoint": "w39_week42_repeat_audit",
    "TP181-TP62-writer-weight": "w39_week42_writer_weight",
    "TP173-display-ceiling": "w39_week42_add_ceiling",
    "TP181-Q82-coverage": "w39_week42_panel_overlap",
    "TP181-TP129-partner": "w39_week42_liking",
    "TP181-TP88-events": "w39_week42_need_auc",
    "TP181-TP44": "w39_week42_pleasantness",
    "TP181-TP44-within": "w39_week42_pleasantness_within",
    "TP181-TP54": "w39_week42_control",
    "TP181-TP54-paired": "w39_week42_control_pair",
    "TP181-TP83": "w39_week42_responsibility",
    "TP181-TP83-unseen": "w39_week42_pride_unseen",
    "TP176-count-halves": "w39_week42_writer_halves",
    "TP181-TP10-unseen": "w39_week42_unseen",
    "TP181-TP35-suddenness": "w39_week42_topup_audit_sudden",
}


def identity(unit):
    return {"unit": unit, "workerPin": lane.pin(Path(__file__).with_name(SOURCES[unit] + ".py"))}


def measure(week, name, dest, check):
    output = dest / "operator-result.json"
    if not output.exists():
        code = guarded_child([sys.executable, "-B", __file__, str(week), name], check)
        if code:
            raise RuntimeError(f"{name} worker stopped before returning its audit")
    data = lane.read(output)
    if any(data[k] != v for k, v in identity(name).items()):
        raise ValueError("Audit worker mismatch")
    return data


if __name__ == "__main__":
    week, unit = Path(sys.argv[1]), sys.argv[2]
    module = importlib.import_module(SOURCES[unit])
    options = {"paired": True} if unit in ("TP181-TP68-paired", "TP181-TP48-paired") else {}
    if unit == "TP181-TP39-disjoint":
        options = {"disjoint": True}
    value = module.measure(week, lambda: check_lock(week, Path(os.environ["W39_BLOCK_DIR"])), **options)
    lane.write(week / "cards" / unit / "operator-result.json", {**value, **identity(unit)})
