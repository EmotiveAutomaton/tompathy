"""Run the isolated synthetic player on IPv4 loopback. No reload, no microphone."""

import os
import secrets
import sys
from pathlib import Path

import uvicorn
from fastapi.responses import FileResponse, Response

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "engine"))
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
from tompathy_engine.serve.app import create_app

PAGES = {"/": "index.html", "/hud.css": "hud.css", "/hud.js": "hud.js", "/voice.svg":"voice.svg"}
HEADERS = {
    "Cache-Control": "no-store",
    "Content-Security-Policy": "default-src 'none'; img-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "microphone=(), camera=(), geolocation=()",
}


def player(token, port=8360):
    inner = create_app(token=token, research_hud=True)

    async def app(scope, receive, send):
        if scope["type"] == "lifespan":
            return await inner(scope, receive, send)
        if scope["type"] != "http":
            return await send({"type": "websocket.close", "code": 1008})
        host = dict(scope["headers"]).get(b"host")
        path = scope["path"]
        if host != f"127.0.0.1:{port}".encode() or scope["client"][0] != "127.0.0.1":
            response = Response(status_code=403)
        elif path in PAGES and scope["method"] == "GET":
            response = FileResponse(ROOT / PAGES[path], headers=HEADERS)
        elif path == "/v1/hud/stream" and scope["method"] == "POST":
            return await inner(scope, receive, send)
        else:
            response = Response(status_code=404)
        return await response(scope, receive, send)

    return app


if __name__ == "__main__":
    key = secrets.token_hex(32)
    print("Open http://127.0.0.1:8360/ and enter this temporary local key")
    print(key)
    uvicorn.run(
        player(key), host="127.0.0.1", port=8360, access_log=False, proxy_headers=False
    )
