# Inside a reply

Run the synthetic instrument from the repository root.

```powershell
.local/readers-venv/Scripts/python.exe research/dec23a_voice_hud/serve.py
```

Open <http://127.0.0.1:8360/> on the same machine. Paste the temporary key printed in that terminal. The player serves two silent, eight-second signals with explicitly timed invented words. Play, pause, resume or restart. After a complete run, move the slider or use the arrow keys to inspect individual frames. Stop the server with Ctrl+C. Do not share the key.

## Signal contract

The ordinary companion has no HUD route by default. The test player exposes only its four assets and the authenticated POST endpoint `/v1/hud/stream`. No microphone, transcript service, storage or external network is used. Short-lived streams retain up to 80 recent tokens in memory. Unfinished streams expire after 60 seconds of inactivity at the next request. A completed session drops its state.

Each POST has a sample `rate` of 8000, 16000, 24000 or 48000 Hz, a `format` of `s16le` or normalized `f32le`, and 1–24 `frames` within 2 MB. A frame contains base64 mono `pcm` covering exactly 250 ms and a `words` array of up to 24 entries. Each `word` has an integer `endMs` strictly after the frame start and at or before its end. Send the temporary key as a bearer token. Read one SSE `hud-frame` event per frame.

For incremental playback send one frame at a time, a random 32-character lowercase hexadecimal `session`, `startMs` starting at 0 and increasing by 250, and `finish` set to false until the final frame. Abort or out-of-order errors require a fresh session. No future token enters a prior event. The marker and suggested response use hand-authored cue counts. Spectral warmth is a power contrast, not an affect rating. The player shows level changes directly and leaves stress uncalibrated.

## Verification · December 23

The local Chrome 159.0.8154.113 check used one disposable GPU-disabled browser. It exercised the temporary key, both fixtures, pause and replay, a completed 32-frame sequence, keyboard scrubbing, reset and all 26 descriptors at desktop and 390-pixel widths. The first run found an icon blocked by the page policy. A local SVG fixed it. The second run passed with no console or request errors. Local images are kept in `.local/r45/dec23a/hud-{start,live,mobile}.png`.

[TP260 synthetic controls](../../docs/exchange/r48/R45-TP260-cal.md) had two joint false calls in 200 and twelve under the rotation check alone. The signal-only timing excludes transport and learned encoders. [TP259](../../docs/exchange/r48/R45-TP259-cal.md) did not qualify a speaker-specific instrument. No clinical, psychological or deployment claim follows.
