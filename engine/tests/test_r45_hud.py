"""Synthetic frames only. No HTTP listener, microphone or provider connection."""

import base64
import json

import numpy as np
import pytest
from fastapi.testclient import TestClient

from tompathy_engine.serve.app import create_app

URL = "/v1/hud/stream"
BASE = "http://127.0.0.1:8360"
TOKEN = "4" * 64
LOCAL = {"Origin": BASE, "Authorization": "Bearer " + TOKEN}


def client(opt=True, host="127.0.0.1"):
    return TestClient(create_app(token=TOKEN, research_hud=opt), base_url=BASE, client=(host, 1100))


def frame(word="try", end=250, format_="<i2"):
    x = np.arange(2000)
    pcm = (np.sin(2 * np.pi * x / 40) * 5000).astype("<i2")
    if format_ == "<f4":
        pcm = (pcm / 32768).astype("<f4")
    return {
        "pcm": base64.b64encode(pcm.tobytes()).decode(),
        "words": [{"word": word, "endMs": end}],
    }


def body(*frames, **kwargs):
    return dict(format="s16le", rate=8000, frames=list(frames), **kwargs)


def test_research_gate():
    data = body(frame())
    with client(False) as c:
        assert (
            c.post(URL, headers={"Authorization": "Bearer " + TOKEN}, json=data).status_code == 404
        )
    with client() as c:
        assert c.post(URL, json=data).status_code == 401
        assert (
            c.post(URL, headers=LOCAL | {"Origin": "https://example.com"}, json=data).status_code
            == 403
        )
        assert c.get("/v1/health", headers=LOCAL).status_code == 403
        assert c.post(URL, headers=LOCAL, content=b"x" * 2000001).status_code == 413
    with client(True, "192.0.2.1") as c:
        assert c.post(URL, headers=LOCAL, json=data).status_code == 403


def test_replay_and_causal_prefix():
    data = body(frame(), frame("wrong", 500))
    with client() as c:

        def post(d):
            return c.post(URL, headers=LOCAL, json=d)

        r = post(data)
        assert r.status_code == 200 and r.headers["content-type"].startswith("text/event-stream")
        assert r.headers["cache-control"] == "no-store" and r.content == post(data).content
        assert r.content.count(b"event: hud-frame") == 2
        parts = r.content.strip().split(b"\n\n")
        row = json.loads(parts[1].split(b"data: ")[1])
        assert row["previous"] == "SEEKING" and row["channel"] == "RAGE" and row["endMs"] == 500
        assert len(row["voice26"]) == 26 and len(row["needs"]) == 4 and len(row["channels"]) == 10
        assert post(body(frame(), frame("help", 500))).content.startswith(parts[0])
        f = body(frame(format_="<f4"))
        f["format"] = "f32le"
        assert post(f).content.strip() == parts[0]
        sid = "d" * 32
        x = post(body(frame(), session=sid, finish=False))
        assert post(body(frame(), session=sid)).status_code == 409
        y = post(body(frame("wrong", 500), session=sid, startMs=250))
        assert x.content + y.content == r.content
        assert post(body(frame("wrong", 500), session=sid, startMs=250)).status_code == 409


@pytest.mark.parametrize(
    "sample",
    [
        body(frame(end=251)),
        body(frame(end=0)),
        body(frame(), startMs=500),
        body(frame() | {"pcm": "bad+"}),
        body(frame() | {"words": ["private-sentinel"]}),
        body(frame(), session="bad"),
        body(frame(), extra="private-sentinel"),
        body(*[frame()] * 25),
        {
            "rate": 8000,
            "format": "f32le",
            "frames": [
                {
                    "pcm": base64.b64encode(np.full(2000, np.nan, dtype="<f4").tobytes()).decode(),
                    "words": [],
                }
            ],
        },
    ],
)
def test_malformed(sample):
    with client() as c:
        r = c.post(URL, json=sample, headers=LOCAL)
        assert r.status_code == 422 and "private-sentinel" not in r.text
