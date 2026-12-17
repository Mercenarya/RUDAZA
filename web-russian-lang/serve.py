# -*- coding: utf-8 -*-
"""
HTTP + AI Agents + Utils Server for Russian Learning Web Application
Supports both Local (127.0.0.1:8080) and Cloud Deployment (Render.com, Railway, etc.)
Endpoints:
  - GET  /api/health
  - POST /api/bot/chat
  - POST /api/practice/random
  - POST /api/practice/check
  - GET  /api/docs/list          (utils/save/docs_save.py + Vector DB stats)
  - POST /api/docs/upload        (utils/save/docs_save.py -> Vector DB pipeline)
  - GET  /api/troubleshoot       (utils/troubleshoot/trouble_shoot.py)
  - POST /api/troubleshoot/quota (utils/troubleshoot/trouble_shoot.py)
"""
import base64
import json
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

WEB_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(WEB_DIR, ".."))
AGENTS_DIR = os.path.join(PROJECT_ROOT, "Agents")
UTILS_SAVE_DIR = os.path.join(PROJECT_ROOT, "utils", "save")
UTILS_TS_DIR = os.path.join(PROJECT_ROOT, "utils", "troubleshoot")

for p in (PROJECT_ROOT, AGENTS_DIR, UTILS_SAVE_DIR, UTILS_TS_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

_AGENTS_LOADED = False
_AGENTS_ERROR = None
run_supporter_agent = None
generate_random_prompt = None
check_russian_translation = None
get_vector_db = None
upload_and_index_document = None
list_uploaded_docs = None
run_full_diagnostics = None
check_agent_quouta = None


def _ensure_agents():
    global _AGENTS_LOADED, _AGENTS_ERROR
    global run_supporter_agent, generate_random_prompt, check_russian_translation, get_vector_db
    global upload_and_index_document, list_uploaded_docs, run_full_diagnostics, check_agent_quouta
    if _AGENTS_LOADED:
        return True
    try:
        from agent_supporter import run_supporter_agent as _sup
        from agent_writing_practice import (
            check_russian_translation as _chk,
            generate_random_prompt as _rnd,
        )
        from vector_db import get_vector_db as _vdb
        from docs_save import (
            list_uploaded_docs as _list_docs,
            upload_and_index_document as _upload_doc,
        )
        from trouble_shoot import (
            check_agent_quouta as _quota,
            run_full_diagnostics as _diag,
        )

        run_supporter_agent = _sup
        generate_random_prompt = _rnd
        check_russian_translation = _chk
        get_vector_db = _vdb
        upload_and_index_document = _upload_doc
        list_uploaded_docs = _list_docs
        run_full_diagnostics = _diag
        check_agent_quouta = _quota

        get_vector_db()
        _AGENTS_LOADED = True
        return True
    except Exception as exc:
        _AGENTS_ERROR = str(exc)
        return False


PORT = int(os.environ.get("PORT", 8080))
HOST = os.environ.get("HOST", "0.0.0.0")


class RussianAppRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEB_DIR, **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        super().end_headers()

    def _send_json(self, status_code: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        route = self.path.split("?")[0]
        if route == "/api/health":
            ok = _ensure_agents()
            vdb_stats = get_vector_db().get_stats() if ok and get_vector_db else {}
            self._send_json(200, {
                "status": "ok" if ok else "degraded",
                "agents_loaded": ok,
                "agents_error": _AGENTS_ERROR,
                "vector_db": vdb_stats,
            })
            return

        if route == "/api/docs/list":
            if not _ensure_agents():
                self._send_json(500, {"error": _AGENTS_ERROR})
                return
            self._send_json(200, {
                "docs": list_uploaded_docs(),
                "vector_db": get_vector_db().get_stats(),
            })
            return

        if route == "/api/troubleshoot":
            if not _ensure_agents():
                self._send_json(500, {"error": _AGENTS_ERROR})
                return
            with_quota = "quota=1" in self.path
            report = run_full_diagnostics(port=PORT, check_quota=with_quota)
            self._send_json(200, report)
            return

        super().do_GET()

    def do_POST(self):
        route = self.path.split("?")[0]
        if not route.startswith("/api/"):
            self._send_json(404, {"error": "Endpoint not found"})
            return

        if not _ensure_agents():
            self._send_json(500, {"error": f"Không thể nạp AI Agents & Utils: {_AGENTS_ERROR}"})
            return

        try:
            data = self._read_json_body()
        except Exception as exc:
            self._send_json(400, {"error": f"JSON không hợp lệ: {exc}"})
            return

        try:
            if route == "/api/bot/chat":
                result = run_supporter_agent(
                    message=data.get("message", ""),
                    mode=data.get("mode", "chat"),
                    history=data.get("history"),
                    level=data.get("level"),
                )
                self._send_json(200, result)
                return

            if route == "/api/practice/random":
                result = generate_random_prompt(
                    level=data.get("level", "all"),
                    exclude_id=data.get("exclude_id", ""),
                )
                self._send_json(200, result)
                return

            if route == "/api/practice/check":
                result = check_russian_translation(
                    vietnamese_prompt=data.get("vietnamese", ""),
                    user_russian=data.get("user_russian", ""),
                    level=data.get("level", "all"),
                    reference_russian=data.get("reference_russian", ""),
                )
                self._send_json(200, result)
                return

            if route == "/api/docs/upload":
                filename = data.get("filename", "")
                b64_content = data.get("content_base64", "")
                level = data.get("level", "Tổng hợp")
                if not filename or not b64_content:
                    self._send_json(400, {"error": "Thiếu filename hoặc content_base64."})
                    return
                if "," in b64_content and b64_content.startswith("data:"):
                    b64_content = b64_content.split(",", 1)[1]
                raw_bytes = base64.b64decode(b64_content)
                result = upload_and_index_document(
                    filename=filename,
                    raw_bytes=raw_bytes,
                    level=level,
                )
                self._send_json(200, result)
                return

            if route == "/api/troubleshoot/quota":
                report = run_full_diagnostics(port=PORT, check_quota=True)
                self._send_json(200, report)
                return

            self._send_json(404, {"error": f"Unknown API route: {route}"})
        except Exception as exc:
            self._send_json(500, {"error": str(exc)})


def run_server():
    _ensure_agents()
    server_address = (HOST, PORT)
    httpd = ThreadingHTTPServer(server_address, RussianAppRequestHandler)
    print("=" * 60)
    print("🚀 SERVER TIẾNG NGA, AI AGENTS & UTILS ĐÃ KHỞI CHẠY!")
    print(f"👉 Listening on: http://{HOST}:{PORT}")
    print(f"👉 Truy cập cục bộ: http://127.0.0.1:{PORT}")
    if _AGENTS_LOADED and get_vector_db:
        st = get_vector_db().get_stats()
        print(f"📚 Vector DB: {st.get('total_chunks', 0)} chunks từ {st.get('unique_sources', 0)} tài liệu")
    print("=" * 60)
    sys.stdout.flush()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nĐang tắt server...")
        httpd.server_close()
        sys.exit(0)


if __name__ == "__main__":
    run_server()
