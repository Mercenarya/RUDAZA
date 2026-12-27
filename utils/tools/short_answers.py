# -*- coding: utf-8 -*-
import os
import re
import sys
import time
from typing import Any, Dict, List, Optional

import pandas as pd

CURRENT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(CURRENT, "..", ".."))
if ROOT not in sys.path:
    sys.path.append(ROOT)
AGENTS_DIR = os.path.join(ROOT, "Agents")

DATA = os.path.join(ROOT, "data")
EXCERCISES = os.path.join(DATA, "exercises.xlsx")
SHORT_ANSWERS = os.path.join(DATA, "short_answers.xlsx")
RESULTS = os.path.join(DATA, "results.xlsx")

SHORT_ANSWER_COLUMNS = ["exc_id", "context", "answers"]

SAMPLE_SHORT_ANSWERS = [
    {
        "exc_id": 1,
        "context": "Dịch sang tiếng Nga: 'Xin chào' (trang trọng)",
        "answers": "Здравствуйте",
    },
    {
        "exc_id": 2,
        "context": "Điền dạng đúng của 'Москва' ở Cách 6: Я живу в ... (Tôi sống ở Mát-xcơ-va).",
        "answers": "Москве",
    },
    {
        "exc_id": 3,
        "context": "Chia động từ 'работать' (làm việc) ở ngôi 'он/она' thì hiện tại:",
        "answers": "работает",
    },
    {
        "exc_id": 4,
        "context": "Dịch sang tiếng Nga: 'Cảm ơn rất nhiều'",
        "answers": "Большое спасибо | Спасибо большое",
    },
    {
        "exc_id": 5,
        "context": "Điền đại từ sở hữu đúng cho danh từ giống cái 'книга': Это ... (của tôi) книга.",
        "answers": "моя",
    },
    {
        "exc_id": 6,
        "context": "Dịch sang tiếng Nga: 'Tôi là sinh viên' (nam)",
        "answers": "Я студент",
    },
    {
        "exc_id": 7,
        "context": "Chia động từ 'читать' (đọc) ở ngôi 'я' thì hiện tại:",
        "answers": "читаю",
    },
    {
        "exc_id": 8,
        "context": "Điền giới từ chỉ nơi chốn: Книга лежит ... столе. (Quyển sách nằm trên bàn).",
        "answers": "на",
    },
]


def _ensure_short_answers_file(filename: str = SHORT_ANSWERS) -> pd.DataFrame:
    """Đảm bảo file short_answers.xlsx tồn tại và có đúng cấu trúc cột."""
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    if not os.path.exists(filename) or os.path.getsize(filename) == 0:
        df = pd.DataFrame(columns=SHORT_ANSWER_COLUMNS)
        df.to_excel(filename, index=False, engine="openpyxl")
        return df

    df = pd.read_excel(filename, engine="openpyxl").fillna("")
    for col in SHORT_ANSWER_COLUMNS:
        if col not in df.columns:
            df[col] = ""
    return df[SHORT_ANSWER_COLUMNS]


def _normalize_text(text: str) -> str:
    """Chuẩn hóa câu trả lời ngắn để so khớp linh hoạt (không phân biệt hoa/thường, dấu câu cuối)."""
    cleaned = str(text or "").strip().lower()
    cleaned = re.sub(r"[.!?,;:«»\"'()]+", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def list_short_answers(filename: str = SHORT_ANSWERS) -> Dict[str, Any]:
    """Đọc toàn bộ câu hỏi trả lời ngắn từ data/short_answers.xlsx."""
    try:
        df = _ensure_short_answers_file(filename)
        rows = []
        for idx, row in df.iterrows():
            ctx = str(row.get("context", "")).strip()
            ans = str(row.get("answers", "")).strip()
            if not ctx and not ans:
                continue
            raw_id = row.get("exc_id", idx + 1)
            try:
                exc_id = int(raw_id)
            except (TypeError, ValueError):
                exc_id = idx + 1
            rows.append({
                "exc_id": exc_id,
                "context": ctx,
                "answers": ans,
            })
        return {
            "total": len(rows),
            "path": filename,
            "data": rows,
        }
    except Exception as error:
        return {"total": 0, "path": filename, "data": [], "error": str(error)}


def add_short_answer(
    context: str,
    answers: str,
    exc_id: Optional[int] = None,
    filename: str = SHORT_ANSWERS,
) -> Dict[str, Any]:
    """Thêm một câu hỏi trả lời ngắn mới vào data/short_answers.xlsx."""
    try:
        ctx = str(context or "").strip()
        ans = str(answers or "").strip()
        if not ctx or not ans:
            return {"ok": False, "message": "Vui lòng nhập đầy đủ câu hỏi và đáp án.", "data": []}

        df = _ensure_short_answers_file(filename)
        if exc_id is None:
            existing_ids = pd.to_numeric(df["exc_id"], errors="coerce").dropna()
            exc_id = int(existing_ids.max()) + 1 if len(existing_ids) > 0 else 1

        new_row = pd.DataFrame([{"exc_id": int(exc_id), "context": ctx, "answers": ans}])
        df = pd.concat([df, new_row], ignore_index=True)
        df.to_excel(filename, index=False, engine="openpyxl")
        res = list_short_answers(filename)
        res["ok"] = True
        res["message"] = f"Đã thêm câu trả lời ngắn ID #{exc_id}."
        return res
    except Exception as error:
        return {"ok": False, "message": str(error), "data": []}


def update_short_answer(
    exc_id: int,
    context: str,
    answers: str,
    filename: str = SHORT_ANSWERS,
) -> Dict[str, Any]:
    """Cập nhật câu hỏi trả lời ngắn theo exc_id."""
    try:
        df = _ensure_short_answers_file(filename)
        mask = pd.to_numeric(df["exc_id"], errors="coerce") == int(exc_id)
        if not mask.any():
            return {"ok": False, "message": f"Không tìm thấy exc_id = {exc_id}.", "data": list_short_answers(filename)["data"]}

        df.loc[mask, "context"] = str(context or "").strip()
        df.loc[mask, "answers"] = str(answers or "").strip()
        df.to_excel(filename, index=False, engine="openpyxl")
        res = list_short_answers(filename)
        res["ok"] = True
        res["message"] = f"Đã cập nhật câu hỏi ID #{exc_id}."
        return res
    except Exception as error:
        return {"ok": False, "message": str(error), "data": []}


def remove_short_answer(exc_id: int, filename: str = SHORT_ANSWERS) -> Dict[str, Any]:
    """Xóa câu hỏi trả lời ngắn theo exc_id."""
    try:
        df = _ensure_short_answers_file(filename)
        mask = pd.to_numeric(df["exc_id"], errors="coerce") == int(exc_id)
        if not mask.any():
            return {"ok": False, "message": f"Không tìm thấy exc_id = {exc_id}.", "data": list_short_answers(filename)["data"]}

        df = df[~mask].reset_index(drop=True)
        df.to_excel(filename, index=False, engine="openpyxl")
        res = list_short_answers(filename)
        res["ok"] = True
        res["message"] = f"Đã xóa câu hỏi ID #{exc_id}."
        return res
    except Exception as error:
        return {"ok": False, "message": str(error), "data": []}


def seed_sample_short_answers(filename: str = SHORT_ANSWERS, overwrite: bool = False) -> Dict[str, Any]:
    """Nạp bộ câu hỏi trả lời ngắn tiếng Nga mẫu vào data/short_answers.xlsx."""
    try:
        df = _ensure_short_answers_file(filename)
        if len(df) > 0 and not overwrite:
            res = list_short_answers(filename)
            res["ok"] = True
            res["message"] = f"File đã có {len(df)} câu hỏi."
            return res

        sample_df = pd.DataFrame(SAMPLE_SHORT_ANSWERS)[SHORT_ANSWER_COLUMNS]
        sample_df.to_excel(filename, index=False, engine="openpyxl")
        res = list_short_answers(filename)
        res["ok"] = True
        res["message"] = f"Đã nạp {len(SAMPLE_SHORT_ANSWERS)} câu hỏi mẫu vào {os.path.basename(filename)}."
        return res
    except Exception as error:
        return {"ok": False, "message": str(error), "data": []}


def check_short_answer(
    user_answer: str,
    expected_answer: str = "",
    exc_id: Optional[int] = None,
    filename: str = SHORT_ANSWERS,
) -> Dict[str, Any]:
    """Kiểm tra đáp án người học nhập vào (hỗ trợ nhiều đáp án phân tách bằng | hoặc /)."""
    try:
        target_expected = str(expected_answer or "").strip()
        if not target_expected and exc_id is not None:
            df = _ensure_short_answers_file(filename)
            mask = pd.to_numeric(df["exc_id"], errors="coerce") == int(exc_id)
            if mask.any():
                target_expected = str(df.loc[mask, "answers"].iloc[0]).strip()

        norm_user = _normalize_text(user_answer)
        candidates = [
            _normalize_text(part)
            for part in re.split(r"\s*(?:\||/)\s*", target_expected)
            if _normalize_text(part)
        ]

        # Hỗ trợ so khớp cả khi người học gõ 'е' thay cho 'ё'
        norm_user_ye = norm_user.replace("ё", "е")
        candidates_ye = [c.replace("ё", "е") for c in candidates]

        is_correct = bool(norm_user) and (norm_user in candidates or norm_user_ye in candidates_ye)
        return {
            "is_correct": is_correct,
            "user_answer": str(user_answer or "").strip(),
            "expected_answer": target_expected,
            "message": "Chính xác!" if is_correct else f"Chưa chính xác. Đáp án chuẩn: {target_expected}",
        }
    except Exception as error:
        return {"is_correct": False, "error": str(error), "message": str(error)}


def check_status_datashet(filename):
    try:
        if not os.path.exists(filename):
            return {
                "message": f"{filename} is not exists."
            }

        columns = ["exc_id", "context", "answers"]
        if os.path.getsize(filename) == 0:
            print(f"{filename} is blank.")
            pd.DataFrame(columns=columns).to_excel(
                filename, index=False, engine="openpyxl"
            )
            return {
                "message": f"{filename} is now filled fields."
            }

        df = pd.read_excel(filename, engine="openpyxl")
        check_data_insights = len(df)
        if check_data_insights == 0:
            print(f"{filename} is blank.")
            if list(df.columns) != columns:
                pd.DataFrame(columns=columns).to_excel(
                    filename, index=False, engine="openpyxl"
                )
            return {
                "message": f"{filename} is now filled fields."
            }

        return {
            "message": f"{filename} is ready ({check_data_insights} rows)."
        }

    except Exception as error:
        return {
            "message": str(error)
        }


def generate_short_answers(filename: str):
    try:
        exc_id = []
        context_queue = []
        answers_queue = []

        if not os.path.exists(filename):
            return {
                "message": f"{filename} is not exists."
            }

        if os.path.getsize(filename) == 0:
            df = pd.DataFrame(columns=["exc_id", "context", "answers"])
        else:
            df = pd.read_excel(filename, engine="openpyxl")

        if len(df) == 0:
            num_exc = int(input("Enter number of exercises: "))
            for obj in range(num_exc):
                context = input(f"[{obj}]: Enter your context for short Answer: ")
                answers = input(f"[{obj}]: Right Answer: ")

                exc_id.append(obj)
                context_queue.append(context)
                answers_queue.append(answers)

            df_results = pd.DataFrame(
                {
                    "exc_id": exc_id,
                    "context": context_queue,
                    "answers": answers_queue
                }
            )
            df_results.to_excel(
                filename, index=False, engine="openpyxl"
            )

            return {
                "message": f"All data have been uploaded at {filename}."
            }

        return {
            "message": f"{filename} already has {len(df)} rows."
        }

    except Exception as error:
        return {
            "message": str(error)
        }
        
if __name__ == "__main__":
    print(check_status_datashet(SHORT_ANSWERS))
    time.sleep(2)
    print(generate_short_answers(SHORT_ANSWERS))