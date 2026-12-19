# One step warmer

Open a local practice editor with 24 invented choices. It runs separately from the Chrome extension.

```powershell
$env:PYTHONPATH = 'scripts;engine;.local/week-20261129/week42'
& .local/readers-venv/Scripts/python.exe -B scripts/w39_dec19c_editor.py --host 127.0.0.1 --port 8765
```

Visit [the editor](http://127.0.0.1:8765/). Stop the server with Ctrl+C. Only the loopback address is accepted. Use `--rules-only` to exercise the controls without any saved forecasts. The server keeps research files outside its four-route allowlist.

1. Start with “I can't take this on.” Choose a slightly warmer reply, preview it and apply the edit.
2. Let the requester insist. The refusal still binds. Undo to inspect the previous state.
3. Let the writer change their mind. Acceptance is now available. Withdraw the instruction or hide the matching choice and inspect why a change is blocked.

**How to read it.** The forecast concerns a historical menu choice. The filter follows the explicit instruction. The model label distinguishes a position-only estimate from a two-part fit. Without a verified local score the editor uses rules and withholds the forecast. No new message is sent, no participant material is served and reloading discards the working copy.

Run `node scripts/check-dec19c-editor.cjs` from the project root for the isolated browser exercise. See the [campaign return](../../docs/exchange/THEORY_RETURN_2026-12-20_C.md) for comparison and coverage limits.
