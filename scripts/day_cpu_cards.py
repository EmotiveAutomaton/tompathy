"""Serial handoffs for the Round 38 workstation. Source preparation has no scientific verdict."""

PREVIOUS = {
    "TP81": None,
    "TP83": "TP81",
    "TP81-family": "TP83",
    "TP85-short": "TP83",
    "TP81-family-confirm": "TP85-short",
    "TP86-inputs": "TP85-short",
    "TP86-inputs-b": "TP85-short",
    "TP86": "TP86-inputs-b",
    "TP86-confirm": "TP86-inputs-b",
    "TP86-independent": "TP86-inputs-b",
    "TP86-check": "TP86-inputs-b",
    "TP85-blog": "TP86-check",
    "TP85-blog-confirm": "TP86-check",
    "TP80": "TP85-blog-confirm",
    "TP80-confirm": "TP85-blog-confirm",
    "TP88-agreement": "TP80",
    "TP88-agreement-confirm": "TP80-confirm",
    "TP87-components": "TP88-agreement-confirm",
    "TP87-channel-inputs": "TP87-components",
    "TP87-channel-inputs-confirm": "TP87-components",
    "TP87-links": "TP87-channel-inputs-confirm",
    "TP87-held-inputs": "TP87-links",
    "TP87-held-orientations": "TP87-held-inputs",
    "TP87-linear-map": "TP87-held-inputs",
    "TP87-held-controls": "TP87-linear-map",
    "TP87-held-tables": "TP87-held-controls",
    "TP90": "TP87-held-tables",
    "TP82-tag-inputs": "TP90",
    "TP82-short-tags": "TP82-tag-inputs",
}

HELD_CHAIN = (
    "TP87-held-controls",
    "TP87-held-tables",
    "TP90",
    "TP82-tag-inputs",
    "TP82-short-tags",
)
RECOVERY = {original + "-resume": original for original in HELD_CHAIN}
for attempt, original in RECOVERY.items():
    parent = PREVIOUS[original]
    PREVIOUS[attempt] = parent + "-resume" if parent in HELD_CHAIN else parent

PREVIOUS["TP82-blog-inputs"] = "TP82-short-tags-resume"
PREVIOUS["TP82-blog"] = "TP82-blog-inputs"
PREVIOUS["TP84-tag"] = "TP82-blog"
PREVIOUS["DU-standing-inputs"] = "TP84-tag"
PREVIOUS["TP67-agency-prefix"] = "DU-standing-inputs"
PREVIOUS["TP74-chat-prefix"] = "TP67-agency-prefix"
PREVIOUS["TP77-standing-extension"] = "TP74-chat-prefix"
PREVIOUS["TP88-bw"] = "TP77-standing-extension"
PREVIOUS["TP88-discrimination"] = "TP88-bw"
PREVIOUS["TP82-marks"] = "TP88-discrimination"

PREVIOUS["TP88-discrimination-resume"] = "TP88-bw"
PREVIOUS["TP82-marks-resume"] = "TP88-discrimination-resume"
PREVIOUS["TP84-mark-rosters"] = "TP82-marks-resume"
PREVIOUS["TP84-marks"] = "TP84-mark-rosters"
PREVIOUS["TP77-event-ratings"] = "TP84-marks"
PREVIOUS["TP84-mark-rosters-late"] = "TP82-marks-resume"
PREVIOUS["TP84-marks-late"] = "TP84-mark-rosters-late"
PREVIOUS["TP77-event-ratings-late"] = "TP84-marks-late"
PREVIOUS["TP77-forum-sentences"] = "TP77-event-ratings-late"


def protocol(card):
    if card.endswith("-late"):
        return card.removesuffix("-late")
    if card in ("TP88-discrimination-resume", "TP82-marks-resume"):
        return card.removesuffix("-resume")
    if card in ("DU-standing-inputs", "TP67-agency-prefix"):
        return "DU-standing-chat"
    if card == "TP88-bw":
        return "TP88-agreement"
    card = RECOVERY.get(card, card)
    if card.startswith("TP87-held-"):
        return "TP87-held"
    if card.startswith("TP87-channel-inputs"):
        return "TP87-components"
    if card.startswith("TP86"):
        return "TP86"
    return card.removesuffix("-confirm")
