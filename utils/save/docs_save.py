# -*- coding: utf-8 -*-
"""
Academic Document Upload & Vector DB Ingestion Utility (utils/save/docs_save.py)
- Làm sạch tên file, kiểm tra định dạng & dung lượng an toàn
- Lưu tài liệu học thuật vào Ngôn ngữ Nga 🇷🇺/Tai_lieu_hoc_thuat/
- Tự động đẩy tài liệu mới vào pipeline Vector DB của Agents
"""
import os
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List
from uuid import uuid4

CURRENT = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT, "..", ".."))
AGENTS_DIR = os.path.join(PROJECT_ROOT, "Agents")

for p in (PROJECT_ROOT, AGENTS_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

DEFAULT_UPLOAD_DIR = Path(PROJECT_ROOT) / "Ngôn ngữ Nga 🇷🇺" / "Tai_lieu_hoc_thuat"
ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx", ".txt", ".md"}
MAX_BYTES = 20 * 1024 * 1024  # 20MB


def sanitize_filename(filename: str) -> str:
    """Làm sạch tên file, loại bỏ đường dẫn và ký tự nguy hiểm."""
    raw_name = Path(filename or "").name
    stem = Path(raw_name).stem
    ext = Path(raw_name).suffix.lower()

    safe_stem = re.sub(r"[^A-Za-z0-9_-]+", "_", stem).strip("_")
    if not safe_stem:
        safe_stem = uuid4().hex[:12]

    return f"{safe_stem}{ext}"


def copy_doc_manual(
    src_file: str | Path,
    target_dir: str | Path = DEFAULT_UPLOAD_DIR,
    allowed_extensions: set[str] = ALLOWED_EXTENSIONS,
    max_bytes: int = MAX_BYTES,
) -> Path:
    src = Path(src_file)
    if not src.is_file():
        raise FileNotFoundError(f"Không tìm thấy file: {src}")

    size = src.stat().st_size
    if size == 0 or size > max_bytes:
        raise ValueError("Kích thước file không hợp lệ (tối đa 20MB).")

    safe_name = sanitize_filename(src.name)
    ext = Path(safe_name).suffix.lower()
    if ext not in allowed_extensions:
        raise ValueError(f"Định dạng file '{ext}' không được phép.")

    dest_folder = Path(target_dir).resolve()
    dest_folder.mkdir(parents=True, exist_ok=True)

    dest_path = (dest_folder / safe_name).resolve()
    if dest_folder not in dest_path.parents:
        raise ValueError("Đường dẫn lưu file không hợp lệ.")

    if dest_path.exists():
        dest_path = dest_folder / f"{dest_path.stem}_{uuid4().hex[:8]}{ext}"

    with open(src, "rb") as f_in, open(dest_path, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out, length=64 * 1024)

    return dest_path


def save_uploaded_bytes(
    filename: str,
    raw_bytes: bytes,
    target_dir: str | Path = DEFAULT_UPLOAD_DIR,
    allowed_extensions: set[str] = ALLOWED_EXTENSIONS,
    max_bytes: int = MAX_BYTES,
) -> Path:
    """Lưu dữ liệu file upload (bytes) từ giao diện Web vào thư mục tài liệu học thuật."""
    if not raw_bytes or len(raw_bytes) == 0:
        raise ValueError("File upload rỗng.")
    if len(raw_bytes) > max_bytes:
        raise ValueError(f"Dung lượng file vượt quá giới hạn cho phép ({max_bytes // (1024 * 1024)}MB).")

    safe_name = sanitize_filename(filename)
    ext = Path(safe_name).suffix.lower()
    if ext not in allowed_extensions:
        raise ValueError(f"Định dạng '{ext}' không được hỗ trợ. Chỉ nhận: {', '.join(sorted(allowed_extensions))}")

    dest_folder = Path(target_dir).resolve()
    dest_folder.mkdir(parents=True, exist_ok=True)

    dest_path = (dest_folder / safe_name).resolve()
    if dest_folder not in dest_path.parents:
        raise ValueError("Đường dẫn lưu file không hợp lệ.")

    if dest_path.exists():
        dest_path = dest_folder / f"{dest_path.stem}_{uuid4().hex[:8]}{ext}"

    with open(dest_path, "wb") as f_out:
        f_out.write(raw_bytes)

    return dest_path


def upload_and_index_document(
    filename: str,
    raw_bytes: bytes,
    level: str = "Tổng hợp",
    target_dir: str | Path = DEFAULT_UPLOAD_DIR,
) -> Dict[str, Any]:
    """Lưu tài liệu upload và đưa ngay vào pipeline Vector DB cho AI Agent."""
    saved_path = save_uploaded_bytes(filename=filename, raw_bytes=raw_bytes, target_dir=target_dir)

    from vector_db import get_vector_db
    db = get_vector_db()
    ingest_res = db.ingest_file(saved_path, level=level)

    return {
        "success": True,
        "filename": saved_path.name,
        "saved_path": str(saved_path),
        "size_bytes": saved_path.stat().st_size,
        "level": level,
        "vector_db": ingest_res,
    }


def list_uploaded_docs(target_dir: str | Path = DEFAULT_UPLOAD_DIR) -> List[Dict[str, Any]]:
    """Liệt kê danh sách các tài liệu học thuật đã tải lên hệ thống."""
    folder = Path(target_dir)
    if not folder.exists():
        return []
    items = []
    for fpath in sorted(folder.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        if fpath.is_file() and fpath.suffix.lower() in ALLOWED_EXTENSIONS:
            st = fpath.stat()
            items.append({
                "filename": fpath.name,
                "size_bytes": st.st_size,
                "size_kb": round(st.st_size / 1024, 1),
                "modified_at": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            })
    return items



def save_uploaded_bytes(
    filename: str,
    raw_bytes: bytes,
    target_dir: str | Path = DEFAULT_UPLOAD_DIR,
    allowed_extensions: set[str] = ALLOWED_EXTENSIONS,
    max_bytes: int = MAX_BYTES,
) -> Path:
    """Lưu dữ liệu file upload (bytes) từ giao diện Web vào thư mục tài liệu học thuật."""
    if not raw_bytes or len(raw_bytes) == 0:
        raise ValueError("File upload rỗng.")
    if len(raw_bytes) > max_bytes:
        raise ValueError(f"Dung lượng file vượt quá giới hạn cho phép ({max_bytes // (1024 * 1024)}MB).")

    safe_name = sanitize_filename(filename)
    ext = Path(safe_name).suffix.lower()
    if ext not in allowed_extensions:
        raise ValueError(f"Định dạng '{ext}' không được hỗ trợ. Chỉ nhận: {', '.join(sorted(allowed_extensions))}")

    dest_folder = Path(target_dir).resolve()
    dest_folder.mkdir(parents=True, exist_ok=True)

    dest_path = (dest_folder / safe_name).resolve()
    if dest_folder not in dest_path.parents:
        raise ValueError("Đường dẫn lưu file không hợp lệ.")

    if dest_path.exists():
        dest_path = dest_folder / f"{dest_path.stem}_{uuid4().hex[:8]}{ext}"

    with open(dest_path, "wb") as f_out:
        f_out.write(raw_bytes)

    return dest_path


def upload_and_index_document(
    filename: str,
    raw_bytes: bytes,
    level: str = "Tổng hợp",
    target_dir: str | Path = DEFAULT_UPLOAD_DIR,
) -> Dict[str, Any]:
    """Lưu tài liệu upload và đưa ngay vào pipeline Vector DB cho AI Agent."""
    saved_path = save_uploaded_bytes(filename=filename, raw_bytes=raw_bytes, target_dir=target_dir)

    from vector_db import get_vector_db
    db = get_vector_db()
    ingest_res = db.ingest_file(saved_path, level=level)

    return {
        "success": True,
        "filename": saved_path.name,
        "saved_path": str(saved_path),
        "size_bytes": saved_path.stat().st_size,
        "level": level,
        "vector_db": ingest_res,
    }


def list_uploaded_docs(target_dir: str | Path = DEFAULT_UPLOAD_DIR) -> List[Dict[str, Any]]:
    """Liệt kê danh sách các tài liệu học thuật đã tải lên hệ thống."""
    folder = Path(target_dir)
    if not folder.exists():
        return []
    items = []
    for fpath in sorted(folder.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        if fpath.is_file() and fpath.suffix.lower() in ALLOWED_EXTENSIONS:
            st = fpath.stat()
            items.append({
                "filename": fpath.name,
                "size_bytes": st.st_size,
                "size_kb": round(st.st_size / 1024, 1),
                "modified_at": datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            })
    return items