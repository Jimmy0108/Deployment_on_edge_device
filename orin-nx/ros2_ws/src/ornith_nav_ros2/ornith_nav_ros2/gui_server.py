"""Ornith 導航抽取的簡易網頁 GUI（取代 llama-server 內建聊天頁的特化版本）。

啟動:
  ros2 run ornith_nav_ros2 nav_gui
  # 或
  python3 -m ornith_nav_ros2.gui_server

預設 http://127.0.0.1:8090/
"""

from __future__ import annotations

import http.client
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from ornith_nav_ros2.prompts import build_messages, parse_places

SERVER_URL = os.environ.get("ORNITH_SERVER_URL", "http://127.0.0.1:8080")
GUI_HOST = os.environ.get("ORNITH_GUI_HOST", "127.0.0.1")
GUI_PORT = int(os.environ.get("ORNITH_GUI_PORT", "8090"))
MAX_TOKENS = int(os.environ.get("ORNITH_MAX_TOKENS", "64"))

_LOCK = threading.Lock()
_HTTP: http.client.HTTPConnection | None = None


def _post(payload: dict) -> dict:
    global _HTTP
    url = urlparse(SERVER_URL)
    host = url.hostname or "127.0.0.1"
    port = url.port or 80
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    with _LOCK:
        last_exc: Exception | None = None
        for _ in range(2):
            try:
                if _HTTP is None:
                    _HTTP = http.client.HTTPConnection(host, port, timeout=120)
                _HTTP.request("POST", "/v1/chat/completions", body=body,
                              headers={"Content-Type": "application/json"})
                resp = _HTTP.getresponse()
                data = resp.read()
                if resp.status != 200:
                    raise RuntimeError(f"HTTP {resp.status}: {data[:300].decode('utf-8', 'replace')}")
                return json.loads(data)
            except Exception as exc:  # noqa: BLE001
                last_exc = exc
                try:
                    if _HTTP is not None:
                        _HTTP.close()
                except Exception:  # noqa: BLE001
                    pass
                _HTTP = None
        assert last_exc is not None
        raise last_exc


def extract(query: str) -> dict:
    messages, lang = build_messages(query)
    payload = {
        "messages": messages,
        "max_tokens": MAX_TOKENS,
        "temperature": 0.0,
        "top_k": 1,
        "chat_template_kwargs": {"enable_thinking": False},
    }
    resp = _post(payload)
    content = ""
    try:
        content = resp["choices"][0]["message"].get("content") or ""
    except Exception:  # noqa: BLE001
        pass
    timings = resp.get("timings") or {}
    places = parse_places(content)
    return {
        "success": True,
        "lang": lang,
        "places": places,
        "places_text": ",".join(places),
        "raw": content.strip(),
        "prefill_ms": round(float(timings.get("prompt_ms", 0.0)), 1),
        "decode_ms": round(float(timings.get("predicted_ms", 0.0)), 1),
        "cache_n": int(timings.get("cache_n", 0)),
        "prompt_n": int(timings.get("prompt_n", 0)),
        "decode_tps": round(float(timings.get("predicted_per_second", 0.0)), 2),
    }


HTML = """<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ornith 導航地點抽取</title>
<style>
  :root { color-scheme: dark; }
  body { font-family: system-ui, -apple-system, "Noto Sans TC", sans-serif;
         margin: 0; background: #0f1115; color: #e6e6e6; }
  .wrap { max-width: 820px; margin: 0 auto; padding: 28px 20px 60px; }
  h1 { font-size: 20px; font-weight: 600; margin: 0 0 6px; }
  .sub { color: #8b93a1; font-size: 13px; margin-bottom: 22px; }
  textarea { width: 100%; min-height: 96px; box-sizing: border-box; padding: 12px 14px;
             border-radius: 10px; border: 1px solid #2a2f3a; background: #171a21;
             color: #e6e6e6; font-size: 15px; line-height: 1.5; resize: vertical; }
  button { margin-top: 10px; padding: 10px 18px; border-radius: 9px; border: 0;
           background: #4f8cff; color: white; font-size: 14px; font-weight: 600;
           cursor: pointer; }
  button:disabled { opacity: .5; cursor: default; }
  .out { margin-top: 22px; border: 1px solid #2a2f3a; border-radius: 10px;
         background: #141821; padding: 16px; min-height: 60px; }
  .places { font-size: 22px; font-weight: 700; color: #7ee2a8; word-break: break-all; }
  .meta { color: #8b93a1; font-size: 12px; margin-top: 10px; line-height: 1.7; }
  .raw { margin-top: 10px; color: #c8ceda; font-size: 13px; white-space: pre-wrap; }
  code { color: #9fc3ff; }
</style>
</head>
<body>
<div class="wrap">
  <h1>Ornith 導航地點抽取</h1>
  <div class="sub">輸入一句路線描述，輸出依實際通行順序的地點清單。固定前綴會走 llama.cpp prefix cache。</div>
  <textarea id="q" placeholder="例如：從大廳往會議室走，途中經過櫃檯"></textarea>
  <button id="go">抽取</button>
  <div class="out">
    <div class="places" id="places">—</div>
    <div class="meta" id="meta"></div>
    <div class="raw" id="raw"></div>
  </div>
</div>
<script>
const q = document.getElementById('q');
const go = document.getElementById('go');
const places = document.getElementById('places');
const meta = document.getElementById('meta');
const raw = document.getElementById('raw');
async function run() {
  const text = q.value.trim();
  if (!text) return;
  go.disabled = true; places.textContent = '…'; meta.textContent = ''; raw.textContent = '';
  const t0 = performance.now();
  try {
    const r = await fetch('/api/extract', {method: 'POST', headers: {'Content-Type': 'application/json'},
                                           body: JSON.stringify({query: text})});
    const d = await r.json();
    if (!d.success) throw new Error(d.error || 'failed');
    const wall = performance.now() - t0;
    places.textContent = d.places_text || '（無）';
    meta.innerHTML = `lang <code>${d.lang}</code> · wall <code>${wall.toFixed(0)} ms</code> · ` +
      `prefill <code>${d.prefill_ms} ms</code> · decode <code>${d.decode_ms} ms</code> · ` +
      `cache_n <code>${d.cache_n}</code> · prompt_n <code>${d.prompt_n}</code> · ` +
      `decode <code>${d.decode_tps} tok/s</code>`;
    raw.textContent = d.raw ? `raw: ${d.raw}` : '';
  } catch (e) {
    places.textContent = '錯誤';
    meta.textContent = String(e);
  } finally {
    go.disabled = false;
  }
}
go.addEventListener('click', run);
q.addEventListener('keydown', e => { if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') run(); });
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # noqa: A003
        pass

    def _send(self, code: int, body: bytes, content_type: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):  # noqa: N802
        if self.path in ("/", "/index.html"):
            self._send(200, HTML.encode("utf-8"), "text/html; charset=utf-8")
        else:
            self._send(404, b"not found", "text/plain")

    def do_POST(self):  # noqa: N802
        if self.path != "/api/extract":
            self._send(404, b"not found", "text/plain")
            return
        try:
            n = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(n) or b"{}")
            query = str(data.get("query", "")).strip()
            if not query:
                self._send(400, json.dumps({"success": False, "error": "empty query"}).encode(), "application/json")
                return
            result = extract(query)
            self._send(200, json.dumps(result, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")
        except Exception as exc:  # noqa: BLE001
            self._send(500, json.dumps({"success": False, "error": str(exc)}, ensure_ascii=False).encode("utf-8"),
                       "application/json; charset=utf-8")


def main() -> None:
    server = ThreadingHTTPServer((GUI_HOST, GUI_PORT), Handler)
    print(f"Ornith nav GUI: http://{GUI_HOST}:{GUI_PORT}/  (server={SERVER_URL})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
