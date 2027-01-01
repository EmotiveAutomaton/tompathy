"""Opt-in local instrument. No recording, reader services or inference ledger."""

import asyncio
import base64
import binascii
import re
import time

import numpy as np
from fastapi import HTTPException, Request
from fastapi.responses import StreamingResponse

from undertoms import Stream


def decode(obj):
    if not isinstance(obj, dict) or not {"rate", "format", "frames"} <= obj.keys() <= {
        "rate",
        "format",
        "frames",
        "session",
        "startMs",
        "finish",
    }:
        raise ValueError
    rate, format_, frames = obj["rate"], obj["format"], obj["frames"]
    if type(rate) is not int or rate not in (8000, 16000, 24000, 48000):
        raise ValueError
    if (
        format_ not in ("s16le", "f32le")
        or not isinstance(frames, list)
        or not 1 <= len(frames) <= 24
    ):
        raise ValueError
    session, offset, finish = obj.get("session"), obj.get("startMs", 0), obj.get("finish", True)
    if session is not None and (
        not isinstance(session, str) or not re.fullmatch("[0-9a-f]{32}", session)
    ):
        raise ValueError
    if type(offset) is not int or offset < 0 or offset % 250 or type(finish) is not bool:
        raise ValueError
    if session is None and (offset or not finish):
        raise ValueError
    clean = []
    for i, item in enumerate(frames):
        if (
            not isinstance(item, dict)
            or set(item) != {"pcm", "words"}
            or not isinstance(item["pcm"], str)
        ):
            raise ValueError
        b = base64.b64decode(item["pcm"], validate=True)
        x = np.frombuffer(b, dtype="<f4" if format_ == "f32le" else "<i2")
        if format_ == "s16le":
            x = x.astype(np.float32) / 32768
        if x.shape != (rate // 4,) or not np.isfinite(x).all() or np.max(np.abs(x)) > 1:
            raise ValueError
        start = offset + i * 250
        words = item["words"]
        if not isinstance(words, list) or len(words) > 24:
            raise ValueError
        tokens = []
        for word in words:
            if not isinstance(word, dict) or set(word) != {"endMs", "word"}:
                raise ValueError
            end, text = word["endMs"], word["word"]
            if (
                type(end) is not int
                or not start < end <= start + 250
                or not isinstance(text, str)
                or not 1 <= len(text) <= 64
            ):
                raise ValueError
            if tokens and end < tokens[-1][0]:
                raise ValueError
            tokens.append((end, text))
        clean.append((x, rate, [t for _, t in tokens]))
    return session, offset, finish, clean


def install(app):
    # Partial streams retain only rolling cues and up to 80 tokens. No audio persists.
    states = {}
    busy = set()

    @app.post("/v1/undertoms/stream")
    @app.post("/v1/hud/stream")
    async def hud(request: Request):
        if request.client is None or request.client.host not in ("127.0.0.1", "::1"):
            raise HTTPException(403, "Local player only")
        try:
            sid, offset, finish, batch = decode(await request.json())
        except (ValueError, TypeError, binascii.Error, RecursionError):
            raise HTTPException(422, "Invalid 250 ms frame or word timing") from None
        now = time.monotonic()
        for key, (_, stamp) in list(states.items()):
            if now - stamp > 60:
                del states[key]
        stream = Stream(trajectory=getattr(app.state, "undertoms_trajectory", None))
        if sid is not None:
            if (
                sid in busy
                or (sid in states and states[sid][0].cursor != offset)
                or (sid not in states and offset)
            ):
                raise HTTPException(409, "Missing or out-of-order frame")
            if sid not in states and len(states) + len(busy) >= 8:
                raise HTTPException(429, "Too many open streams")
            busy.add(sid)
            if sid in states:
                stream = states.pop(sid)[0]

        async def emit():
            try:
                for frame in batch:
                    yield await asyncio.get_running_loop().run_in_executor(
                        app.state.pool, stream.step, *frame
                    )
                if sid is not None and not finish:
                    states[sid] = (stream, time.monotonic())
            finally:
                busy.discard(sid)

        return StreamingResponse(
            emit(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
        )
