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

WEB_ROOT = os.path.dirname(os.path.abspath(__file__))
DIST_DIR = os.path.join(WEB_ROOT, "dist")
WEB_DIR = DIST_DIR if os.path.isfile(os.path.join(DIST_DIR, "index.html")) else WEB_ROOT
PROJECT_ROOT = os.path.abspath(os.path.join(WEB_ROOT, ".."))
AGENTS_DIR = os.path.join(PROJECT_ROOT, "Agents")
UTILS_SAVE_DIR = os.path.join(PROJECT_ROOT, "utils", "save")
UTILS_TS_DIR = os.path.join(PROJECT_ROOT, "utils", "troubleshoot")
UTILS_TOOLS_DIR = os.path.join(PROJECT_ROOT, "utils", "tools")

for p in (PROJECT_ROOT, AGENTS_DIR, UTILS_SAVE_DIR, UTILS_TS_DIR, UTILS_TOOLS_DIR):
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
exc_list_sheets = None
exc_read_sheet = None
exc_generate_sheet = None
exc_add_sheet = None
exc_update_data = None
exc_remove_data = None
exc_upload_bytes = None
exc_build_quiz = None
analytics_get_results = None
analytics_evaluate = None
queue_record_answers = None
short_list_answers = None
short_add_answer = None
short_update_answer = None
short_remove_answer = None
short_seed_samples = None
short_check_answer = None


def _ensure_agents():
    global _AGENTS_LOADED, _AGENTS_ERROR
    global run_supporter_agent, generate_random_prompt, check_russian_translation, get_vector_db
    global upload_and_index_document, list_uploaded_docs, run_full_diagnostics, check_agent_quouta
    global exc_list_sheets, exc_read_sheet, exc_generate_sheet, exc_add_sheet, exc_update_data, exc_remove_data, exc_upload_bytes, exc_build_quiz
    global analytics_get_results, analytics_evaluate, queue_record_answers
    global short_list_answers, short_add_answer, short_update_answer, short_remove_answer, short_seed_samples, short_check_answer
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
        from upload_exc import (
            add_sheet as _exc_add,
            build_quiz_from_data as _exc_quiz,
            generate_sheet as _exc_gen,
            list_sheets as _exc_list,
            read_sheet as _exc_read,
            remove_data as _exc_rem,
            update_data as _exc_upd,
            upload_excel_bytes as _exc_up,
        )
        from analytics import (
            evaluate_learning_performance as _ana_eval,
            get_percentages_answer as _ana_res,
        )
        from quiz_queue import record_quiz_answers as _q_rec
        from short_answers import (
            add_short_answer as _sa_add,
            check_short_answer as _sa_chk,
            list_short_answers as _sa_list,
            remove_short_answer as _sa_rem,
            seed_sample_short_answers as _sa_seed,
            update_short_answer as _sa_upd,
        )

        run_supporter_agent = _sup
        generate_random_prompt = _rnd
        check_russian_translation = _chk
        get_vector_db = _vdb
        upload_and_index_document = _upload_doc
        list_uploaded_docs = _list_docs
        run_full_diagnostics = _diag
        check_agent_quouta = _quota
        exc_list_sheets = _exc_list
        exc_read_sheet = _exc_read
        exc_generate_sheet = _exc_gen
        exc_add_sheet = _exc_add
        exc_update_data = _exc_upd
        exc_remove_data = _exc_rem
        exc_upload_bytes = _exc_up
        exc_build_quiz = _exc_quiz
        analytics_get_results = _ana_res
        analytics_evaluate = _ana_eval
        queue_record_answers = _q_rec
        short_list_answers = _sa_list
        short_add_answer = _sa_add
        short_update_answer = _sa_upd
        short_remove_answer = _sa_rem
        short_seed_samples = _sa_seed
        short_check_answer = _sa_chk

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

        if route == "/api/exc/sheets":
            if not _ensure_agents():
                self._send_json(500, {"error": _AGENTS_ERROR})
                return
            self._send_json(200, {"sheets": exc_list_sheets()})
            return

        if route == "/api/exc/read":
            if not _ensure_agents():
                self._send_json(500, {"error": _AGENTS_ERROR})
                return
            from urllib.parse import parse_qs, urlparse
            qs = parse_qs(urlparse(self.path).query)
            sheet_name = qs.get("sheet", ["exercises.xlsx"])[0]
            self._send_json(200, exc_read_sheet(sheet_name))
            return

        if route == "/api/exc/quiz":
            if not _ensure_agents():
                self._send_json(500, {"error": _AGENTS_ERROR})
                return
            from urllib.parse import parse_qs, urlparse
            qs = parse_qs(urlparse(self.path).query)
            sheet_name = qs.get("sheet", ["all"])[0]
            self._send_json(200, exc_build_quiz(sheet_name))
            return

        if route == "/api/analytics/results":
            if not _ensure_agents():
                self._send_json(500, {"error": _AGENTS_ERROR})
                return
            self._send_json(200, analytics_get_results())
            return

        if route == "/api/short-answers/list":
            if not _ensure_agents():
                self._send_json(500, {"error": _AGENTS_ERROR})
                return
            self._send_json(200, short_list_answers())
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

            if route == "/api/exc/generate":
                res = exc_generate_sheet(data.get("sheet_name", "exercises.xlsx"), data.get("frame", {}))
                self._send_json(200, res)
                return

            if route == "/api/exc/add":
                res = exc_add_sheet(data.get("sheet_name", "exercises.xlsx"), data.get("frame", {}))
                self._send_json(200, res)
                return

            if route == "/api/exc/update":
                raw_frame = data.get("frame", [])
                frame_list = (
                    [
                        raw_frame.get("exercise") if raw_frame.get("exercise") is not None else raw_frame.get("excercise", ""),
                        raw_frame.get("result", ""),
                        raw_frame.get("answers", ""),
                    ]
                    if isinstance(raw_frame, dict)
                    else raw_frame
                )
                res = exc_update_data(
                    data.get("sheet_name", "exercises.xlsx"),
                    int(data.get("exc_id", 0)),
                    frame_list,
                )
                self._send_json(200, res)
                return

            if route == "/api/exc/remove":
                res = exc_remove_data(
                    data.get("sheet_name", "exercises.xlsx"),
                    int(data.get("exc_id", 0)),
                )
                self._send_json(200, res)
                return

            if route == "/api/exc/upload":
                filename = data.get("filename", "exercises.xlsx")
                b64_content = data.get("content_base64", "")
                if "," in b64_content and b64_content.startswith("data:"):
                    b64_content = b64_content.split(",", 1)[1]
                raw_bytes = base64.b64decode(b64_content)
                res = exc_upload_bytes(filename, raw_bytes)
                self._send_json(200, res)
                return

            if route == "/api/analytics/save":
                items = data.get("items", [])
                append = bool(data.get("append", True))
                self._send_json(200, queue_record_answers(items, append=append))
                return

            if route == "/api/analytics/evaluate":
                web_history = data.get("history", [])
                self._send_json(200, analytics_evaluate(web_history=web_history))
                return

            if route == "/api/short-answers/add":
                res = short_add_answer(
                    context=data.get("context", ""),
                    answers=data.get("answers", ""),
                    exc_id=data.get("exc_id"),
                )
                self._send_json(200, res)
                return

            if route == "/api/short-answers/update":
                res = short_update_answer(
                    exc_id=int(data.get("exc_id", 0)),
                    context=data.get("context", ""),
                    answers=data.get("answers", ""),
                )
                self._send_json(200, res)
                return

            if route == "/api/short-answers/remove":
                res = short_remove_answer(exc_id=int(data.get("exc_id", 0)))
                self._send_json(200, res)
                return

            if route == "/api/short-answers/seed":
                res = short_seed_samples(overwrite=bool(data.get("overwrite", False)))
                self._send_json(200, res)
                return

            if route == "/api/short-answers/check":
                res = short_check_answer(
                    user_answer=data.get("user_answer", ""),
                    expected_answer=data.get("expected_answer", ""),
                    exc_id=data.get("exc_id"),
                )
                self._send_json(200, res)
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
