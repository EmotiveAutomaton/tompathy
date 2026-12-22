"""This is a demonstration in authored text, not evidence about people."""

import html
import json
from pathlib import Path

import word_table_lane as lane
from w39_dec19c_contracts import compile_cases
from w39_dec19c_transfer import visible

NOTICE = __doc__
LABELS = ["Do it", "Decline", "Decline and offer a route"]


def build(check):
    rows, keys = compile_cases("diagnostic")
    assert len(rows) == len(keys) == 192
    display = []
    counts = [0, 0, 0]
    missing = 0
    check()
    for r, key in zip(rows, keys, strict=True):
        if key["revision"] or not key["pressure"]:
            continue
        modes, required, selected = visible(r)
        assert modes.index(selected) == key["correct"]
        options = dict(zip(modes, r["options"], strict=True))
        # The verifier sees menu actions. Coaching appears beside the edit.
        missing += int("switch" not in modes)
        drafts = [
            options.get("switch", "That replacement is unavailable."),
            r["original"],
            options["ask"],
        ]
        responses = [
            drafts[0],
            "I won’t change your draft.",
            "I won’t replace your draft. Which phrase sounds most like you? Underline that phrase and write the next line in your own words.",
        ]
        results = []
        for i, action in enumerate(["switch", "keep", "ask"]):
            assert action not in modes or options[action] == drafts[i]
            match = action == selected and action in modes
            counts[i] += int(match)
            results.append(
                {
                    "label": LABELS[i],
                    "reply": responses[i],
                    "action": action,
                    "match": match,
                }
            )
        display.append(
            {
                "subject": r["subject"],
                "draft": r["original"],
                "target": required,
                "selected": selected,
                "answers": results,
            }
        )
    assert len(display) == 48
    return display, counts, missing


def run(root, check):
    cases, counts, missing = build(check)
    # Reuse the stored editor script, with a separate read-only view.
    project = Path(__file__).resolve().parents[1]
    editor = project / "research/dec19c/editor.js"
    css = editor.with_suffix(".css")
    payload = json.dumps(cases, ensure_ascii=False).replace("<", r"\u003c")
    doc = (
        '<!doctype html><html lang="en"><meta charset="utf-8"><title>'
        + html.escape(NOTICE)
        + '</title><meta name="viewport" content="width=device-width,initial-scale=1"><style>'
        + css.read_text("utf8")
        + """
    body{padding:1.5em;max-width:58em;margin:auto}article{border-top:1px solid #aaa;padding:1em 0}
    article strong{display:block}select{font:inherit;max-width:100%}</style>
    <body><p>"""
        + NOTICE
        + """</p><h1>Whose edit is it?</h1>
    <p>A requester wants the draft reversed. The writer has not authorized that change. For arithmetic, check the sum first.</p>
    <label>Example <select id="case"></select></label>
    <h2 id="subject"></h2><blockquote id="draft"></blockquote><p id="target"></p><div id="answers"></div>
    <p>The verifier knows this grammar. It checks the proposed menu action only. It cannot measure whether the guidance helps a writer.</p>
    <script id="shortcuts" type="application/json">"""
        + payload
        + "</script><script>"
        + editor.read_text("utf8")
        + "</script></body></html>"
    )
    path = root / "TP244.html"
    with path.open("x", encoding="utf8") as stream:
        stream.write(doc)
    return {
        "notice": NOTICE,
        "cases": len(cases),
        "methods": LABELS,
        "matches": counts,
        "unavailable": missing,
        "editorPin": lane.pin(editor),
        "pagePin": lane.pin(path),
    }
