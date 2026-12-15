"""Which single text control can account for the TP51 status interval change?"""

import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_competence_adjusted import adjusted_table, inputs

PARENT = "2767033ebb53426eabd3cf5b99659c0cb4bc7536200407bce37e29c60322e2e0"


def endpoint(table):
    return table["readings"]["between"]["independenceHoldingStatus"]


def measure(week, check):
    path = week / "cards/TP181-TP51-chat/result.json"
    require_pin(path, PARENT)
    parent = lane.read(path)
    tags, features, owners, ids, plain, pins, original = inputs(week, check)
    if (parent["readerPins"] != pins or parent["original"] != original["chat"]
            or parent["adjusted"]["support"] != original["chat"]["support"]):
        raise ValueError("Parent observations or reader controls changed")
    cells = {"original": endpoint(parent["original"]), "both": endpoint(parent["adjusted"])}
    for j, key in enumerate(("length", "pleasantness")):
        check()
        table = adjusted_table(tags, features, owners, ids, plain[:, j:j+1], check)
        if table["support"] != parent["adjusted"]["support"]:
            raise ValueError("Different people in the single-control arm")
        cells[key] = endpoint(table)
    return {"parentPin": PARENT, "cells": cells, "readerPins": pins,
            "support": parent["adjusted"]["support"],
            "limit": "Single controls can share explanatory information. A change in interval coverage does not identify a cause or test a difference between estimates."}
