"""Only synthetic vectors and local, in-memory frames."""

import base64
import json
import numpy as np
import pytest
from fastapi.testclient import TestClient

from cones.support import rivals, scores
from tompathy import SpeechConeText
from tompathy_engine.serve.app import create_app

TOKEN = "2" * 64
PATH = "/v1/undertoms/stream"


def test_stream_gate_and_mirror():
    packet = dict(format="s16le", rate=8000, frames=[dict(
        pcm=base64.b64encode(bytes(4000)).decode(),
        words=[dict(word="fear", endMs=250)])])
    options = dict(base_url="http://127.0.0.1:8360", client=("127.0.0.1", 1210))
    auth = {"Authorization": "Bearer " + TOKEN}
    with TestClient(create_app(token=TOKEN), **options) as c:
        assert c.post(PATH, json=packet, headers=auth).status_code == 404
    with TestClient(create_app(token=TOKEN, research_hud=True), **options) as c:
        assert c.post(PATH, json=packet).status_code == 401
        assert c.post(PATH, json=packet, headers=auth | {"Origin": "https://example.com"}).status_code == 403
        a = c.post(PATH, json=packet, headers=auth)
        assert a.status_code == 200
        assert a.content == c.post("/v1/hud/stream", json=packet, headers=auth).content
        event = json.loads(a.content.split(b"data: ")[1])["undertoms"]
        assert not event["qualified"] and len(event["colors"]) == 10
        assert event["seekingDrop"] is None and "fear" not in event["upstream"].lower()


@pytest.mark.parametrize("k", [10, 13])
def test_cones_permutation_and_smooth_variance(k):
    x = np.random.default_rng(63).dirichlet(np.ones(k), 256)
    np.testing.assert_allclose(scores(x[None]), scores(x[None, :, ::-1]))
    a, b = rivals(x)[2]
    assert np.linalg.matrix_rank(b) == k - 1
    np.testing.assert_allclose(np.sum(a**2), np.sum(b**2))


@pytest.mark.parametrize("k", [10, 13])
def test_text_map_has_no_access_to_excluded_targets(k):
    g = np.arange(30) % 5
    rng = np.random.default_rng(k)
    x, y = rng.normal(size=(30, 384)), rng.dirichlet(np.ones(k), size=30)
    def fit(g, leakage=.1):
        return SpeechConeText.fit(x, y, g, tr, tune, test, route="S2", leakage=leakage)
    tr, tune, test = g < 3, g == 3, g == 4
    model = fit(g)
    y[~tr] = np.nan
    np.testing.assert_allclose(fit(g)(x), model(x))
    with pytest.raises(ValueError):
        fit(g, .15)
    with pytest.raises(ValueError):
        fit(g % 3)
