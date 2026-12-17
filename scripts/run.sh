#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_ROOT"

echo "======================================================================"
echo "  KHỞI CHẠY HỆ THỐNG HỌC TIẾNG NGA TOÀN DIỆN & AI AGENTS"
echo "======================================================================"

if ! command -v python3 >/dev/null 2>&1 && ! command -v python >/dev/null 2>&1; then
  echo "[LỖI] Không tìm thấy Python 3 trong PATH."
  exit 1
fi

PY_BIN="python3"
if ! command -v python3 >/dev/null 2>&1; then
  PY_BIN="python"
fi

echo "[1/3] Kiểm tra thư viện Python..."
if ! "$PY_BIN" -c "import pypdf, sklearn, openai, docx" >/dev/null 2>&1; then
  echo "    Đang cài đặt thư viện từ web-russian-lang/requirements.txt..."
  "$PY_BIN" -m pip install -r "web-russian-lang/requirements.txt"
fi

echo "[2/3] Kiểm tra Vector DB..."
if [ ! -f "Agents/vector_store/russian_vectordb.pkl" ]; then
  echo "    Đang khởi tạo Vector DB từ Ngôn ngữ Nga 🇷🇺/ và docs/..."
  "$PY_BIN" "Agents/vector_db.py"
fi

echo "[3/3] Khởi động Server tại http://127.0.0.1:${PORT:-8080} ..."
exec "$PY_BIN" "web-russian-lang/serve.py"

