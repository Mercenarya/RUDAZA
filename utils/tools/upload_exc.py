# -*- coding: utf-8 -*-
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd

CURRENT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(CURRENT))
if ROOT not in sys.path:
    sys.path.append(ROOT)
DATA = os.path.join(ROOT, "data")


def _safe_sheet_path(sheet_name: str) -> str:
    os.makedirs(DATA, exist_ok=True)
    clean_name = Path(sheet_name or "exercises.xlsx").name
    if not clean_name.lower().endswith(".xlsx"):
        clean_name = f"{clean_name}.xlsx"
    return os.path.join(DATA, clean_name)


def _extract_exercise_text(frame: Dict[str, Any]) -> str:
    return str(frame.get("exercise") if frame.get("exercise") is not None else frame.get("excercise", "")).strip()


def list_sheets() -> List[Dict[str, Any]]:
    """Liệt kê tất cả các file Excel (.xlsx) trong thư mục data/."""
    os.makedirs(DATA, exist_ok=True)
    sheets = []
    for fname in sorted(os.listdir(DATA)):
        if fname.lower().endswith(".xlsx") and not fname.startswith("~$"):
            fpath = os.path.join(DATA, fname)
            try:
                df = pd.read_excel(fpath)
                row_count = len(df)
            except Exception:
                row_count = 0
            sheets.append({
                "name": fname,
                "size_kb": round(os.path.getsize(fpath) / 1024, 1),
                "rows": row_count,
            })
    return sheets


def read_sheet(sheet_name: str) -> Dict[str, Any]:
    """Đọc toàn bộ dữ liệu từ một file Excel trong data/."""
    try:
        completed_sheet = _safe_sheet_path(sheet_name)
        if not os.path.exists(completed_sheet):
            return {"message": f"{completed_sheet} does not exist", "data": [], "exists": False}
        df = pd.read_excel(completed_sheet)
        df = df.fillna("")
        return {
            "message": "Read successfully",
            "exists": True,
            "sheet_name": os.path.basename(completed_sheet),
            "data": df.to_dict(orient="records"),
        }
    except Exception as error:
        return {"message": f"System Error - {error}", "data": [], "exists": False}


def upload_excel_bytes(sheet_name: str, raw_bytes: bytes) -> Dict[str, Any]:
    """Lưu file .xlsx tải lên vào data/ và đọc lại nội dung."""
    try:
        if not raw_bytes:
            return {"message": "File Excel rỗng."}
        completed_sheet = _safe_sheet_path(sheet_name)
        with open(completed_sheet, "wb") as f:
            f.write(raw_bytes)
        df = pd.read_excel(completed_sheet).fillna("")
        return {
            "message": f"Uploaded {os.path.basename(completed_sheet)} successfully",
            "sheet_name": os.path.basename(completed_sheet),
            "data": df.to_dict(orient="records"),
        }
    except Exception as error:
        return {"message": f"System Error - {error}"}


def generate_sheet(sheet_name: str, frame: Dict[str, Any]) -> Dict[str, Any]:
    """
    Tạo mới hoặc ghi đè file Excel (.xlsx) trong data/ với dòng dữ liệu đầu tiên.
    """
    try:
        completed_sheet = _safe_sheet_path(sheet_name)
        existed = os.path.exists(completed_sheet)
        row = {
            "exc_id": int(frame["exc_id"]),
            "exercise": _extract_exercise_text(frame),
            "result": str(frame.get("result", "")).strip(),
            "answers": str(frame.get("answers", "")).strip(),
        }
        df = pd.DataFrame([row])
        df.to_excel(completed_sheet, index=False)
        message = (
            f"{os.path.basename(completed_sheet)} đã được ghi đè với dữ liệu mới"
            if existed
            else f"{os.path.basename(completed_sheet)} đã được tạo mới thành công"
        )
        return {
            "message": message,
            "sheet_name": os.path.basename(completed_sheet),
            "data": df.to_dict(orient="records"),
        }
    except OSError as oserror:
        return {"message": f"System Error - {oserror}"}
    except Exception as error:
        return {"message": f"System Error - {error}"}


def add_sheet(sheet_name: str, frame: Dict[str, Any]) -> Dict[str, Any]:
    """
    Thêm một dòng bài tập mới vào file Excel đã có (hoặc tự tạo nếu chưa tồn tại).
    """
    try:
        completed_sheet = _safe_sheet_path(sheet_name)
        new_row = {
            "exc_id": int(frame["exc_id"]),
            "exercise": _extract_exercise_text(frame),
            "result": str(frame.get("result", "")).strip(),
            "answers": str(frame.get("answers", "")).strip(),
        }
        if os.path.exists(completed_sheet):
            df = pd.read_excel(completed_sheet)
            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        else:
            df = pd.DataFrame([new_row])
        df.to_excel(completed_sheet, index=False)
        df = df.fillna("")
        return {
            "message": "Data added successfully",
            "sheet_name": os.path.basename(completed_sheet),
            "data": df.to_dict(orient="records"),
        }
    except OSError as oserror:
        return {"message": f"System Error - {oserror}"}
    except Exception as error:
        return {"message": f"System Error - {error}"}


def remove_data(sheet_name: str, exc_id: int) -> Dict[str, Any]:
    """
    Xóa một dòng bài tập theo exc_id khỏi file Excel.
    """
    try:
        completed_sheet = _safe_sheet_path(sheet_name)
        if os.path.exists(completed_sheet):
            df = pd.read_excel(completed_sheet)
            df = df[df["exc_id"] != int(exc_id)]
            df.to_excel(completed_sheet, index=False)
            df = df.fillna("")
            return {
                "message": "Data removed successfully",
                "sheet_name": os.path.basename(completed_sheet),
                "data": df.to_dict(orient="records"),
            }
        return {"message": f"{completed_sheet} does not exist"}
    except OSError as oserror:
        return {"message": f"System Error - {oserror}"}
    except Exception as error:
        return {"message": f"System Error - {error}"}


def update_data(sheet_name: str, exc_id: int, frame_results: list) -> Dict[str, Any]:
    """
    Cập nhật thông tin bài tập theo exc_id trong file Excel.
    Tham số `frame` là kiểu list: [exercise, result, answers]
    (hoặc [exc_id, exercise, result, answers], hoặc list chứa 1 dict).
    """
    try:
        completed_sheet = _safe_sheet_path(sheet_name)
        if os.path.exists(completed_sheet):
            df = pd.read_excel(completed_sheet)
            string_results = ','.join(str(r).strip() for r in frame_results if str(r).strip())
            
            if exc_id in df["exc_id"].values:
                df.loc[df["exc_id"] == exc_id, ["result"]] = string_results
                df.to_excel(completed_sheet, index=False)
                df = df.fillna("")
            else:
                return {"message": f"Exercise ID {exc_id} not found in {completed_sheet}"}
            return {
                "message": "Data updated successfully",
                "sheet_name": os.path.basename(completed_sheet),
                "data": df.to_dict(orient="records"),
            }
        return {"message": f"{completed_sheet} does not exist"}
    except OSError as oserror:
        return {"message": f"System Error - {oserror}"}
    except Exception as error:
        return {"message": f"System Error - {error}"}


def _parse_quiz_options(raw_result: str) -> List[str]:
    """Tách chuỗi lựa chọn từ Excel (dạng 'A. ..., B. ...' hoặc xuống dòng) thành list 4 lựa chọn."""
    text = str(raw_result or "").strip()
    if not text:
        return []

    # Ưu tiên tách theo nhãn A. B. C. D.
    labeled = re.split(r"(?:,|\n|\s)+(?=[A-Da-d]\.\s)", text)
    if len(labeled) >= 2:
        cleaned = [re.sub(r"^[A-Da-d]\.\s*", "", opt).strip().rstrip(",") for opt in labeled if opt.strip()]
        if cleaned:
            return cleaned

    # Fallback tách theo xuống dòng hoặc dấu phẩy
    if "\n" in text:
        parts = [p.strip() for p in text.splitlines() if p.strip()]
    else:
        parts = [p.strip() for p in text.split(",") if p.strip()]
    return parts


def _resolve_correct_index(raw_answer: str, options: List[str]) -> int:
    """Chuyển đáp án dạng chữ cái ('A'-'D') hoặc văn bản sang index (0-based)."""
    ans = str(raw_answer or "").strip()
    if not ans or not options:
        return 0

    letter_map = {"A": 0, "B": 1, "C": 2, "D": 3}
    upper = ans.upper().rstrip(".")
    if upper in letter_map and letter_map[upper] < len(options):
        return letter_map[upper]

    # Nếu đáp án là số 1-4
    if ans.isdigit():
        idx = int(ans) - 1
        if 0 <= idx < len(options):
            return idx

    # So khớp trực tiếp nội dung text
    ans_lower = ans.lower()
    for idx, opt in enumerate(options):
        if opt.lower() == ans_lower or ans_lower in opt.lower():
            return idx
    return 0


def build_quiz_from_data(sheet_name: str = "all") -> Dict[str, Any]:
    """
    Đọc các file .xlsx trong thư mục data/ và chuyển đổi thành bộ câu hỏi trắc nghiệm
    tương thích hoàn toàn với hệ thống Quiz trên Web.
    """
    os.makedirs(DATA, exist_ok=True)
    if sheet_name and sheet_name.lower() != "all":
        target_files = [Path(_safe_sheet_path(sheet_name)).name]
    else:
        target_files = [
            f for f in sorted(os.listdir(DATA))
            if f.lower().endswith(".xlsx") and not f.startswith("~$")
        ]

    questions: List[Dict[str, Any]] = []
    loaded_sheets: List[str] = []

    for fname in target_files:
        fpath = os.path.join(DATA, fname)
        if not os.path.isfile(fpath):
            continue
        try:
            df = pd.read_excel(fpath).fillna("")
            loaded_sheets.append(fname)
            sheet_stem = Path(fname).stem
            for idx, row in df.iterrows():
                q_text = str(row.get("exercise", "")).strip()
                if not q_text:
                    continue
                options = _parse_quiz_options(str(row.get("result", "")))
                if len(options) < 2:
                    continue
                raw_ans = str(row.get("answers", "")).strip()
                correct_idx = _resolve_correct_index(raw_ans, options)
                exc_id = row.get("exc_id", idx + 1)

                questions.append({
                    "id": f"DATA_{sheet_stem}_{exc_id}",
                    "level": "DATA",
                    "sourceSheet": fname,
                    "topic": f"Bộ đề data/{fname}",
                    "type": "single",
                    "question": q_text.replace("\n", "<br/>"),
                    "options": options,
                    "correctAnswer": correct_idx,
                    "explanation": f"Đáp án chuẩn từ data/{fname} (ID #{exc_id}): {raw_ans} — {options[correct_idx]}",
                })
        except Exception as exc:
            print(f"[upload_exc] Lỗi đọc {fname}: {exc}")

    return {
        "total": len(questions),
        "sheets": loaded_sheets,
        "questions": questions,
    }


if __name__ == "__main__":
    sheet_name = "exercises.xlsx"
    options = int(input("Enter 1 to generate sheet, 2 to add data, 3 to remove data, 4 to update data: "))
    while True:
        if options == 1:
            exc_id = int(input("Enter exercise ID: "))
            excercise = input("Enter exercise: ")
            results = []
            for rs in range(4):
                result = input(f"Enter result {rs + 1}: ")
                results.append(result)
            results = ", ".join(results)
            answers = input("Enter answers: ")
            frame = {"exc_id": exc_id, "excercise": excercise, "result": results, "answers": answers}
            print(generate_sheet(sheet_name, frame))
        elif options == 2:
            exc_id = int(input("Enter exercise ID: "))
            excercise = input("Enter exercise: ")
            result = input("Enter result: ")
            answers = input("Enter answers: ")
            frame = {"exc_id": exc_id, "excercise": excercise, "result": result, "answers": answers}
            print(add_sheet(sheet_name, frame))
        elif options == 3:
            exc_id = int(input("Enter exercise ID to remove: "))
            print(remove_data(sheet_name, exc_id))
        elif options == 4:
            exc_id = int(input("Enter exercise ID to update: "))
            excercise = input("Enter new exercise: ")
            result = input("Enter new result: ")
            answers = input("Enter new answers: ")
            frame = [excercise, result, answers]
            print(update_data(sheet_name, exc_id, frame))
        else:
            print("Invalid option. Please enter a valid option.")
            break
