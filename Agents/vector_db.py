# -*- coding: utf-8 -*-
"""
Russian Language Vector Database (RAG)
Indexes reference documents from:
  - Ngôn ngữ Nga 🇷🇺/ (PDFs, DOCX, TXT, MD)
  - docs/ (Markdown roadmaps & grammar guides)
Supports full rebuild (build_and_save) and incremental file ingestion (ingest_file).
"""
import os
import pickle
import re
from pathlib import Path
from typing import List, Dict, Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

try:
    import docx
except ImportError:
    docx = None

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOCS_DIR = os.path.join(PROJECT_ROOT, "docs")
SOURCE_DIR = os.path.join(PROJECT_ROOT, "Ngôn ngữ Nga 🇷🇺")
VECTOR_STORE_DIR = os.path.join(os.path.dirname(__file__), "vector_store")
INDEX_PATH = os.path.join(VECTOR_STORE_DIR, "russian_vectordb.pkl")


def _clean_text(text: str) -> str:
    if not text:
        return ""
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _chunk_text(text: str, chunk_size: int = 750, overlap: int = 120) -> List[str]:
    text = _clean_text(text)
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        if end < len(text):
            break_pos = max(
                text.rfind("\n", start + int(chunk_size * 0.5), end),
                text.rfind(". ", start + int(chunk_size * 0.5), end),
            )
            if break_pos > start:
                end = break_pos + 1
        chunk = text[start:end].strip()
        if len(chunk) >= 40:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = max(start + 1, end - overlap)
    return chunks


def _infer_level(rel_path: str) -> str:
    upper = rel_path.upper()
    if "A1" in upper or "ПОЕХАЛИ" in upper or "TOCKA" in upper or "TOCHKA" in upper:
        return "A1"
    if "A2" in upper:
        return "A2"
    if "B1" in upper or "ПРОГРЕСС" in upper:
        return "B1"
    if "B2" in upper or "C1" in upper or "ЧИСТАЯ" in upper:
        return "B2-C1"
    return "Tổng hợp"


def extract_records_from_file(
    file_path: str | Path,
    level: str | None = None,
    max_pages_per_pdf: int = 35,
) -> List[Dict[str, Any]]:
    """Extract Vector DB chunk records from a single .pdf, .docx, .txt, or .md file."""
    fpath = Path(file_path).resolve()
    if not fpath.is_file():
        return []

    try:
        rel_path = os.path.relpath(str(fpath), PROJECT_ROOT).replace("\\", "/")
    except ValueError:
        rel_path = fpath.name

    inferred_level = level if level and level != "auto" else _infer_level(rel_path)
    ext = fpath.suffix.lower()
    records: List[Dict[str, Any]] = []

    if ext in {".txt", ".md"}:
        try:
            with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            for idx, chunk in enumerate(_chunk_text(content, chunk_size=800, overlap=140)):
                records.append({
                    "id": f"{rel_path}#c{idx}",
                    "source": rel_path,
                    "level": inferred_level,
                    "page": idx + 1,
                    "text": chunk,
                })
        except Exception as exc:
            print(f"[VectorDB] Lỗi đọc text {rel_path}: {exc}")

    elif ext == ".docx" and docx is not None:
        try:
            d = docx.Document(str(fpath))
            full_text = "\n".join(p.text for p in d.paragraphs if p.text.strip())
            for idx, chunk in enumerate(_chunk_text(full_text)):
                records.append({
                    "id": f"{rel_path}#c{idx}",
                    "source": rel_path,
                    "level": inferred_level,
                    "page": idx + 1,
                    "text": chunk,
                })
        except Exception as exc:
            print(f"[VectorDB] Bỏ qua DOCX {rel_path}: {exc}")

    elif ext == ".pdf" and PdfReader is not None:
        try:
            reader = PdfReader(str(fpath))
            total_pages = len(reader.pages)
            if total_pages <= max_pages_per_pdf:
                page_indices = list(range(total_pages))
            else:
                step = total_pages / max_pages_per_pdf
                page_indices = sorted(set(int(i * step) for i in range(max_pages_per_pdf)))

            for p_idx in page_indices:
                try:
                    page_text = reader.pages[p_idx].extract_text() or ""
                    page_text = _clean_text(page_text)
                    if len(page_text) < 50:
                        continue
                    for c_idx, chunk in enumerate(_chunk_text(page_text, chunk_size=700, overlap=100)):
                        records.append({
                            "id": f"{rel_path}#p{p_idx + 1}c{c_idx}",
                            "source": rel_path,
                            "level": inferred_level,
                            "page": p_idx + 1,
                            "text": chunk,
                        })
                except Exception:
                    continue
        except Exception as exc:
            print(f"[VectorDB] Bỏ qua PDF {rel_path}: {exc}")

    return records


def _extract_markdown_docs() -> List[Dict[str, Any]]:
    records = []
    if not os.path.isdir(DOCS_DIR):
        return records
    for fname in sorted(os.listdir(DOCS_DIR)):
        if fname.endswith(".md"):
            records.extend(extract_records_from_file(os.path.join(DOCS_DIR, fname)))
    return records


def _extract_source_materials(max_pages_per_pdf: int = 35) -> List[Dict[str, Any]]:
    records = []
    if not os.path.isdir(SOURCE_DIR):
        return records

    for root, _, files in os.walk(SOURCE_DIR):
        for fname in sorted(files):
            lower = fname.lower()
            if lower.endswith((".pdf", ".docx", ".txt", ".md")):
                fpath = os.path.join(root, fname)
                records.extend(extract_records_from_file(fpath, max_pages_per_pdf=max_pages_per_pdf))
    return records


class RussianVectorDB:
    """Local TF-IDF Vector Database for Russian learning materials."""

    def __init__(self, index_path: str = INDEX_PATH):
        self.index_path = index_path
        self.records: List[Dict[str, Any]] = []
        self.word_vectorizer: TfidfVectorizer | None = None
        self.char_vectorizer: TfidfVectorizer | None = None
        self.word_matrix = None
        self.char_matrix = None
        self._loaded = False

    def _fit_and_persist(self) -> Dict[str, Any]:
        os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
        corpus = [f"{r['source']} {r['level']} {r['text']}" for r in self.records]

        self.word_vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            max_features=35000,
            sublinear_tf=True,
        )
        self.char_vectorizer = TfidfVectorizer(
            analyzer="char_wb",
            lowercase=True,
            ngram_range=(3, 5),
            max_features=45000,
            sublinear_tf=True,
        )

        self.word_matrix = self.word_vectorizer.fit_transform(corpus)
        self.char_matrix = self.char_vectorizer.fit_transform(corpus)
        self._loaded = True

        payload = {
            "records": self.records,
            "word_vectorizer": self.word_vectorizer,
            "char_vectorizer": self.char_vectorizer,
            "word_matrix": self.word_matrix,
            "char_matrix": self.char_matrix,
        }
        with open(self.index_path, "wb") as f:
            pickle.dump(payload, f)

        sources_count = len(set(r["source"] for r in self.records))
        return {
            "total_chunks": len(self.records),
            "unique_sources": sources_count,
            "index_path": self.index_path,
        }

    def build_and_save(self, max_pages_per_pdf: int = 35) -> Dict[str, Any]:
        print("[VectorDB] Đang trích xuất tài liệu từ docs/ và Ngôn ngữ Nga 🇷🇺/...")
        md_records = _extract_markdown_docs()
        src_records = _extract_source_materials(max_pages_per_pdf=max_pages_per_pdf)
        self.records = md_records + src_records

        if not self.records:
            raise RuntimeError("Không tìm thấy tài liệu nào để lập chỉ mục Vector DB.")

        stats = self._fit_and_persist()
        stats["docs_chunks"] = len(md_records)
        stats["source_materials_chunks"] = len(src_records)
        print(f"[VectorDB] Hoàn tất! {stats['total_chunks']} chunks từ {stats['unique_sources']} tài liệu.")
        return stats

    def ingest_file(self, file_path: str | Path, level: str = "Tổng hợp", max_pages_per_pdf: int = 50) -> Dict[str, Any]:
        """Nạp thêm hoặc cập nhật một tài liệu mới vào Vector DB pipeline ngay lập tức."""
        self.ensure_loaded()
        new_records = extract_records_from_file(file_path, level=level, max_pages_per_pdf=max_pages_per_pdf)
        if not new_records:
            return {
                "ingested": False,
                "source": str(file_path),
                "chunks_added": 0,
                "total_chunks": len(self.records),
                "unique_sources": len(set(r["source"] for r in self.records)),
                "message": "Không trích xuất được nội dung văn bản từ file (có thể file chỉ chứa ảnh scan).",
            }

        source_key = new_records[0]["source"]
        self.records = [r for r in self.records if r["source"] != source_key]
        self.records.extend(new_records)
        stats = self._fit_and_persist()

        return {
            "ingested": True,
            "source": source_key,
            "chunks_added": len(new_records),
            "total_chunks": stats["total_chunks"],
            "unique_sources": stats["unique_sources"],
            "message": f"Đã nạp {len(new_records)} chunks từ '{source_key}' vào Vector DB.",
        }

    def load(self) -> bool:
        if self._loaded:
            return True
        if not os.path.exists(self.index_path):
            return False
        try:
            with open(self.index_path, "rb") as f:
                payload = pickle.load(f)
            self.records = payload["records"]
            self.word_vectorizer = payload["word_vectorizer"]
            self.char_vectorizer = payload["char_vectorizer"]
            self.word_matrix = payload["word_matrix"]
            self.char_matrix = payload["char_matrix"]
            self._loaded = True
            return True
        except Exception as exc:
            print(f"[VectorDB] Lỗi nạp index: {exc}")
            return False

    def ensure_loaded(self) -> None:
        if not self.load():
            self.build_and_save()

    def search(self, query: str, top_k: int = 5, level: str | None = None) -> List[Dict[str, Any]]:
        self.ensure_loaded()
        if not query or not query.strip() or not self.records:
            return []

        q_word = self.word_vectorizer.transform([query])
        q_char = self.char_vectorizer.transform([query])

        word_scores = cosine_similarity(q_word, self.word_matrix).flatten()
        char_scores = cosine_similarity(q_char, self.char_matrix).flatten()
        scores = 0.6 * word_scores + 0.4 * char_scores

        for idx, rec in enumerate(self.records):
            if rec["source"].startswith("docs/"):
                scores[idx] *= 1.15
            if level and level != "all" and rec["level"].upper() == level.upper():
                scores[idx] *= 1.12

        top_indices = np.argsort(scores)[::-1][:top_k]
        results = []
        for idx in top_indices:
            score = float(scores[idx])
            if score <= 0.01:
                continue
            rec = self.records[idx]
            results.append({
                "source": rec["source"],
                "level": rec["level"],
                "page": rec["page"],
                "score": round(score, 4),
                "text": rec["text"],
            })
        return results

    def get_stats(self) -> Dict[str, Any]:
        loaded = self.load()
        if not loaded:
            return {"loaded": False, "total_chunks": 0, "unique_sources": 0}
        return {
            "loaded": True,
            "total_chunks": len(self.records),
            "unique_sources": len(set(r["source"] for r in self.records)),
        }


_SHARED_DB: RussianVectorDB | None = None


def get_vector_db() -> RussianVectorDB:
    global _SHARED_DB
    if _SHARED_DB is None:
        _SHARED_DB = RussianVectorDB()
        _SHARED_DB.ensure_loaded()
    return _SHARED_DB


if __name__ == "__main__":
    db = RussianVectorDB()
    stats = db.build_and_save()
    print("Stats:", stats)
