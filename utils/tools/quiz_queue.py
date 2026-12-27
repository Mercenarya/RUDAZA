# -*- coding: utf-8 -*-
import os
import re
import sys
from typing import Any, Dict, List

import pandas as pd

CURRENT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(CURRENT, "..", ".."))
for p in (ROOT, CURRENT):
    if p not in sys.path:
        sys.path.insert(0, p)

DATA = os.path.join(ROOT, "data")
EXCERCISES = os.path.join(DATA, "exercises.xlsx")
RESULTS = os.path.join(DATA, "results.xlsx")


def spliting_quiz(data: list):
    """Tách chuỗi lựa chọn (vd: 'A. хлеб,B. сыр,...' hoặc xuống dòng) thành 2 queue (alphabet, results)."""
    try:
        alphabet_queue = []
        results_queue = []

        if not data:
            return [], []

        for obj in range(len(data)):
            if isinstance(data[obj], str):
                raw_text = str(data[obj]).strip()
                # Hỗ trợ cả dấu phẩy lẫn xuống dòng giữa các đáp án A. B. C. D.
                labeled = re.split(r"(?:,|\n|\s)+(?=[A-Da-d]\.\s)", raw_text)
                if len(labeled) >= 2:
                    processed_data = [p.strip().rstrip(",") for p in labeled if p.strip()]
                else:
                    processed_data = [p.strip() for p in raw_text.split(",") if p.strip()]
            else:
                processed_data = []

            for item in processed_data:
                parts = item.split(".", 1)
                if len(parts) > 1:
                    alphabet_queue.append(parts[0].strip())
                    results_queue.append(parts[1].strip())
                else:
                    print(f"Warning: Item '{item}' does not contain a '.' and will be skipped.")

        return alphabet_queue, results_queue

    except Exception as e:
        print(f"Error in spliting_quiz: {e}")
        return [], []


def read_results(alphabet_queue: list, results_queue: list, question: str = ""):
    try:
        completed_quiz_rs = []

        if not alphabet_queue or not results_queue:
            print("Warning: One or both of the queues are empty.")
            return []

        for alphabet, result in zip(alphabet_queue, results_queue):
            completed_quiz_rs.append({
                "alphabet": alphabet,
                "result": result,
            })

        return {
            "question": question or "Как будет «bạn bè» по-русски?",
            "data": completed_quiz_rs,
        }

    except Exception as e:
        print(f"Error in read_results: {e}")
        return []


def get_save_answers_from_results(num_quiz: list, results: list, status: list, append: bool = True) -> Dict[str, Any]:
    """Lưu danh sách kết quả làm bài (exc_id, answers, status) vào data/results.xlsx."""
    try:
        os.makedirs(DATA, exist_ok=True)
        new_result = pd.DataFrame({
            "exc_id": num_quiz,
            "answers": results,
            "status": status,
        })

        if append and os.path.exists(RESULTS):
            try:
                existing_df = pd.read_excel(RESULTS)
                combined_df = pd.concat([existing_df, new_result], ignore_index=True)
            except Exception:
                combined_df = new_result
        else:
            combined_df = new_result

        combined_df.to_excel(RESULTS, index=False)
        return {
            "saved": True,
            "path": RESULTS,
            "added": len(new_result),
            "total_rows": len(combined_df),
        }

    except Exception as e:
        print(f"Error in get_save_answers_from_results: {e}")
        return {"saved": False, "error": str(e)}


def record_quiz_answers(items: List[Dict[str, Any]], append: bool = True) -> Dict[str, Any]:
    """Helper cho Web API ghi nhận kết quả từ ReactJS Quiz vào data/results.xlsx."""
    if not items:
        return {"saved": False, "error": "Danh sách kết quả rỗng."}
    num_quiz = [str(it.get("exc_id", "")) for it in items]
    answers = [str(it.get("answers", "")) for it in items]
    status = [str(it.get("status", "Incorrect")) for it in items]
    return get_save_answers_from_results(num_quiz, answers, status, append=append)


def get_answer_from_results(results: list = None):
    """Chế độ chấm trắc nghiệm CLI đọc từ data/exercises.xlsx và lưu vào data/results.xlsx."""
    try:
        assigned_exc_id = []
        final_results = []
        result_status = []

        df = pd.read_excel(EXCERCISES).fillna("")
        for obj in range(len(df)):
            question = str(df.loc[obj, "exercise"]).strip()
            results_label = str(df.loc[obj, "result"]).strip()
            answer_label = str(df.loc[obj, "answers"]).strip().upper()

            if not question or not results_label:
                continue

            print(f"\n[{df.loc[obj, 'exc_id']}] {question}")
            print(results_label)
            candidate_input = input("Enter the candidate's answer (e.g., A, B, C, D): ").strip().upper()
            if not candidate_input:
                print("No input provided. Skipping.")
                continue

            if candidate_input == answer_label:
                print("Correct answer!")
                status = "Correct"
            else:
                print(f"Incorrect answer. The correct answer is: {answer_label}")
                status = "Incorrect"

            assigned_exc_id.append(df.loc[obj, "exc_id"])
            final_results.append(candidate_input)
            result_status.append(status)

        if assigned_exc_id:
            save_res = get_save_answers_from_results(assigned_exc_id, final_results, result_status, append=True)
            print("Saved:", save_res)
        return assigned_exc_id

    except Exception as e:
        print(f"Error in get_answer_from_results: {e}")
        return []


if __name__ == "__main__":
    sample_data = ["A. хлеб,B. сыр,C. чай,D. стол"]
    alphabet_queue, results_queue = spliting_quiz(sample_data)
    get_rs = read_results(alphabet_queue, results_queue)
    print("Sample parsed:", get_rs)
