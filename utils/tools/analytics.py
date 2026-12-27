# -*- coding: utf-8 -*-
import json
import os
import sys
from typing import Any, Dict, List, Optional

import pandas as pd

CURRENT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(CURRENT, "..", ".."))
sys.path.append(ROOT)
AGENTS_DIR = os.path.join(ROOT, "Agents")

DATA = os.path.join(ROOT, "data")
EXCERCISES = os.path.join(DATA, "exercises.xlsx")
RESULTS = os.path.join(DATA, "results.xlsx")


def get_percentages_answer(filename: str = RESULTS) -> Dict[str, Any]:
    """Thống kê số câu đúng, sai và tỷ lệ phần trăm chính xác từ file results.xlsx."""
    try:
        if not os.path.exists(filename):
            return {
                "exists": False,
                "total_answers": 0,
                "correct": 0,
                "incorrect": 0,
                "effort": 0.0,
                "details": [],
                "message": "Chưa có dữ liệu bài làm trong data/results.xlsx.",
            }

        df = pd.read_excel(filename).fillna("")
        exc_size = len(df)
        correct_count = 0
        incorrect_count = 0

        for itm in range(exc_size):
            result_status = str(df.loc[itm, "status"]).strip()
            if result_status == "Correct":
                correct_count += 1
            elif result_status == "Incorrect":
                incorrect_count += 1

        accuracy_pct = round((correct_count / exc_size) * 100, 2) if exc_size > 0 else 0.0

        return {
            "exists": True,
            "total_answers": exc_size,
            "correct": correct_count,
            "incorrect": incorrect_count,
            "effort": accuracy_pct,
            "details": df.tail(30).to_dict(orient="records"),
        }
    except Exception as error:
        return {
            "exists": False,
            "total_answers": 0,
            "correct": 0,
            "incorrect": 0,
            "effort": 0.0,
            "details": [],
            "message": str(error),
        }


def _collect_wrong_topics(results_df: pd.DataFrame) -> List[Dict[str, str]]:
    """Đối chiếu các câu làm sai trong results.xlsx với nội dung câu hỏi trong exercises.xlsx."""
    wrong_items: List[Dict[str, str]] = []
    if results_df.empty or not os.path.exists(EXCERCISES):
        return wrong_items
    try:
        ex_df = pd.read_excel(EXCERCISES).fillna("")
        ex_map = {str(r["exc_id"]).strip(): r for _, r in ex_df.iterrows()}
        for _, row in results_df.iterrows():
            if str(row.get("status", "")).strip() == "Incorrect":
                eid = str(row.get("exc_id", "")).strip()
                matched = ex_map.get(eid)
                wrong_items.append({
                    "exc_id": eid,
                    "user_answer": str(row.get("answers", "")),
                    "question": str(matched["exercise"]) if matched is not None else "",
                    "correct_answer": str(matched["answers"]) if matched is not None else "",
                })
    except Exception:
        pass
    return wrong_items


def evaluate_learning_performance(
    web_history: Optional[List[Dict[str, Any]]] = None,
    filename: str = RESULTS,
) -> Dict[str, Any]:
    """
    Mẫu đánh giá theo nhận xét dựa trên dữ liệu results.xlsx & lịch sử Web,
    đồng thời đề xuất phương pháp cải thiện cho người học và cho hệ thống AI Agents.
    """
    stats = get_percentages_answer(filename)
    wrong_items: List[Dict[str, str]] = []
    if os.path.exists(filename):
        try:
            df = pd.read_excel(filename).fillna("")
            wrong_items = _collect_wrong_topics(df)
        except Exception:
            wrong_items = []

    web_summary = []
    if web_history:
        for h in web_history[:10]:
            web_summary.append(
                f"- Cấp độ {h.get('level', '?')}: {h.get('score', 0)}/{h.get('total', 0)} ({h.get('percentage', 0)}%)"
            )

    total = stats.get("total_answers", 0)
    correct = stats.get("correct", 0)
    incorrect = stats.get("incorrect", 0)
    effort = stats.get("effort", 0.0)

    # Fallback mẫu đánh giá chuẩn hóa nếu offline hoặc chưa có dữ liệu
    def _build_rule_based_report() -> Dict[str, Any]:
        if total == 0 and not web_summary:
            rating = "Chưa có dữ liệu đánh giá"
            comment = (
                "Hệ thống chưa ghi nhận bài làm nào trong data/results.xlsx. "
                "Hãy hoàn thành ít nhất 1 lượt Quiz ở tab Luyện tập để nhận phân tích chi tiết."
            )
        elif effort >= 85:
            rating = "Xuất sắc (Đạt chuẩn TRKI)"
            comment = (
                f"Tỷ lệ chính xác đạt {effort}% ({correct}/{total} câu đúng). "
                "Bạn nắm rất vững các quy tắc cơ bản, sẵn sàng chuyển sang luyện dịch câu phức ở chế độ AI Agent."
            )
        elif effort >= 66:
            rating = "Đạt yêu cầu (Trung bình khá)"
            comment = (
                f"Tỷ lệ chính xác đạt {effort}% ({correct}/{total} câu đúng, {incorrect} câu sai). "
                "Cần rà soát lại các câu sai về biến cách danh từ và chia động từ để vượt ngưỡng an toàn 80%."
            )
        else:
            rating = "Cần củng cố nền tảng"
            comment = (
                f"Tỷ lệ chính xác hiện tại là {effort}% ({correct}/{total} câu đúng, {incorrect} câu sai). "
                "Khuyên dùng bảng tra Ngữ pháp và luyện lại bài giảng A1–A2 trước khi thi thử."
            )

        return {
            "rating": rating,
            "overall_comment": comment,
            "strengths": [
                "Duy trì thói quen làm bài tập trắc nghiệm định kỳ." if total > 0 else "Đã thiết lập đầy đủ kho đề thi và lộ trình."
            ],
            "weaknesses": [
                f"Còn {len(wrong_items)} câu sai cần ôn lại (ID: {', '.join(w['exc_id'] for w in wrong_items[:5])})."
                if wrong_items
                else "Chưa phát hiện lỗi sai lặp lại nghiêm trọng."
            ],
            "agent_improvements": [
                {
                    "agent": "Agent Supporter (agent_supporter.py)",
                    "proposal": "Ưu tiên trích xuất các đoạn giải thích từ Ngôn ngữ Nga 🇷🇺/ kèm ví dụ đối chiếu lỗi hay sai của người học (6 Cách & Thể động từ).",
                },
                {
                    "agent": "Agent Writing Practice (agent_writing_practice.py)",
                    "proposal": "Tự động tăng tần suất random câu tiếng Việt thuộc các chủ đề mà người học trả lời sai nhiều nhất trong results.xlsx.",
                },
                {
                    "agent": "Vector DB (vector_db.py)",
                    "proposal": "Gắn trọng số ưu tiên (boost) cho các tài liệu bài tập chuyên sâu (Russian in Exercises, Thể động từ) khi truy xuất ngữ cảnh sửa lỗi.",
                },
            ],
        }

    try:
        from Agents.agent_supporter import MODEL_NAME, invoke_llm
        from Agents.vector_db import get_vector_db

        wrong_text = "\n".join(
            f"- ID {w['exc_id']}: '{w['question'][:80]}' (Chọn: {w['user_answer']}, Đáp án: {w['correct_answer']})"
            for w in wrong_items[:8]
        ) or "Không có câu sai."

        db = get_vector_db()
        rag_hits = db.search("lỗi ngữ pháp tiếng Nga cách chia động từ luyện tập", top_k=3)
        rag_context = "\n".join(f"- {h['source']}: {h['text'][:250]}" for h in rag_hits)

        system_prompt = (
            "Bạn là Chuyên gia Sư phạm Tiếng Nga & Kiến trúc sư Hệ thống AI Agents.\n"
            "Dựa trên kết quả làm bài thực tế của người học, hãy xuất DUY NHẤT một JSON object hợp lệ gồm:\n"
            "{\n"
            '  "rating": "<Xếp loại ngắn gọn>",\n'
            '  "overall_comment": "<Nhận xét tổng quan về năng lực người học bằng tiếng Việt, súc tích 2-3 câu>",\n'
            '  "strengths": ["<Điểm mạnh 1>", "<Điểm mạnh 2>"],\n'
            '  "weaknesses": ["<Điểm cần khắc phục 1>", "<Điểm cần khắc phục 2>"],\n'
            '  "agent_improvements": [\n'
            '    {"agent": "Agent Supporter", "proposal": "<Đề xuất cải thiện cụ thể cho agent_supporter.py dựa trên lỗi thực tế>"},\n'
            '    {"agent": "Agent Writing Practice", "proposal": "<Đề xuất cải thiện cụ thể cho agent_writing_practice.py>"},\n'
            '    {"agent": "Vector DB Pipeline", "proposal": "<Đề xuất tối ưu truy xuất tài liệu từ Ngôn ngữ Nga 🇷🇺/>"}\n'
            "  ]\n"
            "}"
        )

        user_prompt = (
            f"THỐNG KÊ TỪ data/results.xlsx:\n"
            f"- Tổng câu: {total}, Đúng: {correct}, Sai: {incorrect}, Tỷ lệ chính xác: {effort}%\n"
            f"CÁC CÂU LÀM SAI:\n{wrong_text}\n\n"
            f"LỊCH SỬ WEB GẦN ĐÂY:\n{chr(10).join(web_summary) if web_summary else 'Chưa có'}\n\n"
            f"TÀI LIỆU VECTOR DB:\n{rag_context}"
        )

        raw = invoke_llm(
            [{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
            max_tokens=850,
            temperature=0.3,
        )

        text = raw.strip()
        if "```" in text:
            for part in text.split("```"):
                s = part.strip()
                if s.startswith("json"):
                    s = s[4:].strip()
                if s.startswith("{") and "}" in s:
                    text = s
                    break
        parsed = json.loads(text[text.find("{"):text.rfind("}") + 1])
        return {
            "stats": stats,
            "wrong_items": wrong_items[:10],
            "evaluation": parsed,
            "model": MODEL_NAME,
            "fallback": False,
        }
    except Exception:
        return {
            "stats": stats,
            "wrong_items": wrong_items[:10],
            "evaluation": _build_rule_based_report(),
            "model": "rule-based-evaluator",
            "fallback": True,
        }


if __name__ == "__main__":
    print(json.dumps(get_percentages_answer(RESULTS), ensure_ascii=False, indent=2))
