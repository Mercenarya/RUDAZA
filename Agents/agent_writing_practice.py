# -*- coding: utf-8 -*-
"""
Russian Writing & Translation Practice Agent (Agent Luyện viết & Sửa lỗi ngữ pháp tiếng Nga)
Chức năng:
  1. Random một câu nói tiếng Việt (theo cấp độ A1 - C1) làm mẫu cho người dùng tự dịch sang tiếng Nga.
  2. Kiểm tra lỗi sai ngữ pháp tiếng Nga (Cách/Падеж, Giống, Số, Chia động từ, Thể НСВ/СВ,
     Động từ chuyển động, Chính tả) tham chiếu Vector DB từ thư mục Ngôn ngữ Nga 🇷🇺/ và docs/.
"""
import json
import os
import random
import re
import sys
from difflib import SequenceMatcher
from typing import Any, Dict, List, Optional

AGENTS_DIR = os.path.dirname(os.path.abspath(__file__))
if AGENTS_DIR not in sys.path:
    sys.path.insert(0, AGENTS_DIR)

from agent_supporter import MODEL_NAME, invoke_llm
from vector_db import get_vector_db

# Ngân hàng câu mẫu tiếng Việt theo cấp độ A1 -> B2-C1 (bám sát giáo trình Дорога в Россию & Поехали!)
WRITING_PROMPTS: List[Dict[str, Any]] = [
    # --- A1 ---
    {
        "id": "WP_A1_01",
        "level": "A1",
        "topic": "Giới thiệu bản thân",
        "vietnamese": "Xin chào! Tên tôi là Minh, tôi là sinh viên Việt Nam.",
        "reference_russian": "Здравствуйте! Меня зовут Минь, я вьетнамский студент.",
        "grammar_focus": "Cấu trúc Меня зовут + Tên; Giống đực của tính từ quốc tịch (вьетнамский).",
        "hints": "Здравствуйте! / Меня зовут... / вьетнамский студент",
    },
    {
        "id": "WP_A1_02",
        "level": "A1",
        "topic": "Cách 6 - Nơi chốn",
        "vietnamese": "Bây giờ bạn của tôi đang sống và học tập ở Mát-xcơ-va.",
        "reference_russian": "Сейчас мой друг живёт и учится в Москве.",
        "grammar_focus": "Chia động từ жить (живёт), учиться (учится) ở ngôi thứ 3 số ít và Cách 6 (в Москве).",
        "hints": "Сейчас / мой друг / жить -> живёт / в Москве",
    },
    {
        "id": "WP_A1_03",
        "level": "A1",
        "topic": "Cách 4 - Tân ngữ trực tiếp",
        "vietnamese": "Mỗi buổi tối tôi đều đọc một quyển sách thú vị.",
        "reference_russian": "Каждый вечер я читаю интересную книгу.",
        "grammar_focus": "Cách 4 giống cái cho cụm danh-tính từ: интересная книга -> интересную книгу.",
        "hints": "Каждый вечер / читать / интересная книга -> Cách 4",
    },
    {
        "id": "WP_A1_04",
        "level": "A1",
        "topic": "Thì Quá khứ",
        "vietnamese": "Hôm qua chị gái tôi đã làm việc ở thư viện.",
        "reference_russian": "Вчера моя сестра работала в библиотеке.",
        "grammar_focus": "Thì quá khứ giống cái (-ла: работала) và Cách 6 nơi chốn (в библиотеке).",
        "hints": "Вчера / моя сестра / работать (quá khứ giống cái) / в библиотеке",
    },
    {
        "id": "WP_A1_05",
        "level": "A1",
        "topic": "Cách 4 - Đích đến",
        "vietnamese": "Buổi sáng anh trai tôi đi đến trường đại học.",
        "reference_russian": "Утром мой брат идёт в университет.",
        "grammar_focus": "Động từ chuyển động 1 chiều (идёт) + giới từ в + Cách 4 (университет giữ nguyên).",
        "hints": "Утром / мой брат / идти / в университет",
    },
    {
        "id": "WP_A1_06",
        "level": "A1",
        "topic": "Sở hữu & Số nhiều",
        "vietnamese": "Đây là những quyển vở mới của chúng tôi.",
        "reference_russian": "Это наши новые тетради.",
        "grammar_focus": "Đại từ sở hữu số nhiều (наши) + Tính từ số nhiều (новые) + Danh từ số nhiều (тетрадь -> тетради).",
        "hints": "Это / наш (số nhiều) / новый (số nhiều) / тетрадь (số nhiều)",
    },
    # --- A2 ---
    {
        "id": "WP_A2_01",
        "level": "A2",
        "topic": "Cách 2 - Phủ định với нет",
        "vietnamese": "Rất tiếc, hôm nay tôi không có thời gian rảnh.",
        "reference_russian": "К сожалению, сегодня у меня нет свободного времени.",
        "grammar_focus": "Phủ định 'у меня нет' + Cách 2 (свободное время -> свободного времени).",
        "hints": "К сожалению / у меня нет / свободное время (Cách 2)",
    },
    {
        "id": "WP_A2_02",
        "level": "A2",
        "topic": "Cách 3 - Tuổi tác & Người nhận",
        "vietnamese": "Hôm qua tôi đã gọi điện cho người bạn thân của mình; anh ấy hai mươi tuổi.",
        "reference_russian": "Вчера я звонил своему другу, ему двадцать лет.",
        "grammar_focus": "Động từ звонить + Cách 3 (другу) và cấu trúc tuổi tác Cách 3 (ему 20 лет).",
        "hints": "звонить + C3 / ему ... лет",
    },
    {
        "id": "WP_A2_03",
        "level": "A2",
        "topic": "Cách 5 - Nghề nghiệp & Đồng hành",
        "vietnamese": "Bố tôi làm bác sĩ, còn tôi muốn trở thành kỹ sư giỏi.",
        "reference_russian": "Мой отец работает врачом, а я хочу стать хорошим инженером.",
        "grammar_focus": "Cách 5 chỉ nghề nghiệp sau работать (врачом) và стать (хорошим инженером).",
        "hints": "работать + C5 / хотеть стать + C5",
    },
    {
        "id": "WP_A2_04",
        "level": "A2",
        "topic": "Thể động từ (НСВ vs СВ)",
        "vietnamese": "Hôm qua tôi đã viết bức thư này trong hai tiếng, nhưng vẫn chưa viết xong.",
        "reference_russian": "Вчера я писал это письмо два часа, но ещё не написал его.",
        "grammar_focus": "Quá trình kéo dài dùng НСВ (писал два часа); kết quả hoàn tất dùng СВ (написал).",
        "hints": "писал (НСВ) / два часа / не написал (СВ)",
    },
    {
        "id": "WP_A2_05",
        "level": "A2",
        "topic": "Động từ chuyển động khứ hồi",
        "vietnamese": "Cuối tuần trước chúng tôi đã đi xem kịch ở nhà hát.",
        "reference_russian": "В прошлые выходные мы ходили в театр на спектакль.",
        "grammar_focus": "Chuyến đi khứ hồi trong quá khứ dùng động từ đa chiều (ходили).",
        "hints": "В прошлые выходные / ходить (quá khứ) / в театр",
    },
    {
        "id": "WP_A2_06",
        "level": "A2",
        "topic": "Câu phức với потому что / поэтому",
        "vietnamese": "Trời mưa rất to, vì vậy chúng tôi đã ở nhà và xem phim.",
        "reference_russian": "Шёл сильный дождь, поэтому мы остались дома и смотрели фильм.",
        "grammar_focus": "Liên từ kết quả 'поэтому', động từ phản thân quá khứ (остались) và trạng từ nơi chốn (дома).",
        "hints": "Шёл сильный дождь / поэтому / остаться дома",
    },
    # --- B1 ---
    {
        "id": "WP_B1_01",
        "level": "B1",
        "topic": "Động từ chuyển động có tiền tố",
        "vietnamese": "Khi chúng tôi đến ga, đoàn tàu đã rời khỏi sân ga rồi.",
        "reference_russian": "Когда мы пришли на вокзал, поезд уже отошёл от платформы.",
        "grammar_focus": "Tiền tố ПРИ- (пришли на вокзал) và tiền tố ОТ- (отошёл от платформы + C2).",
        "hints": "прийти на вокзал / отойти от платформы",
    },
    {
        "id": "WP_B1_02",
        "level": "B1",
        "topic": "Mệnh đề mục đích чтобы (khác chủ ngữ)",
        "vietnamese": "Thầy giáo muốn tất cả sinh viên đều vượt qua kỳ thi tiếng Nga thành công.",
        "reference_russian": "Преподаватель хочет, чтобы все студенты успешно сдали экзамен по русскому языку.",
        "grammar_focus": "Mệnh đề 'чтобы' khác chủ ngữ bắt buộc dùng động từ thì Quá khứ (сдали).",
        "hints": "хочет, чтобы + quá khứ (сдали) / экзамен по русскому языку (C3)",
    },
    {
        "id": "WP_B1_03",
        "level": "B1",
        "topic": "Phân từ chủ động",
        "vietnamese": "Cô sinh viên đang đọc sách bên cửa sổ là bạn cùng lớp của tôi.",
        "reference_russian": "Студентка, читающая книгу у окна, — моя однокурсница.",
        "grammar_focus": "Phân từ chủ động hiện tại giống cái (читающая) + Cách 2 nơi chốn (у окна).",
        "hints": "Студентка, читающая... / у окна / однокурсница",
    },
    {
        "id": "WP_B1_04",
        "level": "B1",
        "topic": "Trạng từ động từ (Деепричастие)",
        "vietnamese": "Sau khi tốt nghiệp đại học, anh ấy đã trở về quê hương làm việc.",
        "reference_russian": "Закончив университет, он вернулся на родину работать.",
        "grammar_focus": "Деепричастие hoàn thành thể СВ (Закончив) diễn tả hành động xảy ra trước.",
        "hints": "Закончив (СВ) / вернуться на родину",
    },
    {
        "id": "WP_B1_05",
        "level": "B1",
        "topic": "Câu điều kiện giả định",
        "vietnamese": "Nếu tôi có nhiều thời gian hơn, tôi nhất định sẽ học thêm một ngoại ngữ nữa.",
        "reference_russian": "Если бы у меня было больше времени, я бы обязательно выучил ещё один иностранный язык.",
        "grammar_focus": "Câu giả định không có thật: Если бы + Quá khứ, ... бы + Quá khứ.",
        "hints": "Если бы у меня было... / я бы выучил",
    },
    # --- B2-C1 ---
    {
        "id": "WP_B2_01",
        "level": "B2-C1",
        "topic": "Hủy bỏ kết quả (Аннулирование результата)",
        "vietnamese": "Ai đã mở cửa sổ trong phòng này vậy? Bây giờ cửa đang đóng nhưng bên trong rất lạnh.",
        "reference_russian": "Кто открывал окно в этой комнате? Сейчас оно закрыто, но внутри очень холодно.",
        "grammar_focus": "Kết quả hành động không còn tồn tại ở hiện tại (cửa đã đóng lại) -> bắt buộc dùng НСВ (открывал).",
        "hints": "Кто открывал (НСВ) / оно закрыто (phân từ ngắn)",
    },
    {
        "id": "WP_B2_02",
        "level": "B2-C1",
        "topic": "Đại từ bất định (-то vs -нибудь)",
        "vietnamese": "Nếu có ai đó gọi cho tôi trong lúc họp, hãy nhắn rằng tôi sẽ gọi lại sau.",
        "reference_russian": "Если кто-нибудь позвонит мне во время совещания, передай, что я перезвоню позже.",
        "grammar_focus": "Mệnh đề điều kiện giả định dùng đại từ bất định '-нибудь' (кто-нибудь).",
        "hints": "Если кто-нибудь позвонит / во время совещания",
    },
    {
        "id": "WP_B2_03",
        "level": "B2-C1",
        "topic": "Văn phong học thuật & Danh hóa",
        "vietnamese": "Việc nghiên cứu ngữ pháp tiếng Nga đòi hỏi sự kiên nhẫn và thực hành thường xuyên.",
        "reference_russian": "Изучение русской грамматики требует терпения и регулярной практики.",
        "grammar_focus": "Danh từ hóa động từ (Изучение) + Cách 2 sở hữu (русской грамматики) + требовать + Cách 2.",
        "hints": "Изучение + C2 / требовать + C2 (терпения и практики)",
    },
]


def generate_random_prompt(level: str = "all", exclude_id: str = "") -> Dict[str, Any]:
    """Random một câu tiếng Việt mẫu để người dùng tự dịch sang tiếng Nga."""
    lvl = (level or "all").strip().upper()
    if lvl == "ALL" or not lvl:
        pool = WRITING_PROMPTS
    else:
        pool = [p for p in WRITING_PROMPTS if p["level"].upper() == lvl or lvl in p["level"].upper()]
        if not pool:
            pool = WRITING_PROMPTS

    if exclude_id and len(pool) > 1:
        filtered = [p for p in pool if p["id"] != exclude_id]
        if filtered:
            pool = filtered

    chosen = random.choice(pool)
    return {
        "id": chosen["id"],
        "level": chosen["level"],
        "topic": chosen["topic"],
        "vietnamese": chosen["vietnamese"],
        "reference_russian": chosen["reference_russian"],
        "grammar_focus": chosen["grammar_focus"],
        "hints": chosen["hints"],
    }


def _extract_json_block(raw_text: str) -> Optional[Dict[str, Any]]:
    text = (raw_text or "").strip()
    if "```" in text:
        for part in text.split("```"):
            s = part.strip()
            if s.startswith("json"):
                s = s[4:].strip()
            if s.startswith("{") and "}" in s:
                text = s
                break
    if "{" in text and "}" in text:
        start = text.find("{")
        end = text.rfind("}") + 1
        try:
            obj = json.loads(text[start:end])
            if isinstance(obj, dict):
                return obj
        except Exception:
            return None
    return None


def _offline_grammar_fallback(
    vietnamese_prompt: str,
    user_russian: str,
    reference_russian: str,
    sources_meta: List[Dict[str, Any]],
) -> Dict[str, Any]:
    ref_clean = re.sub(r"[^\w\sа-яА-ЯёЁ]", "", reference_russian.lower()).strip()
    usr_clean = re.sub(r"[^\w\sа-яА-ЯёЁ]", "", user_russian.lower()).strip()
    ratio = SequenceMatcher(None, usr_clean, ref_clean).ratio() if ref_clean else 0.0
    score = int(round(ratio * 100))

    has_cyrillic = bool(re.search(r"[а-яА-ЯёЁ]", user_russian))
    errors = []
    if not has_cyrillic:
        errors.append({
            "wrong_part": user_russian,
            "correction": reference_russian,
            "error_type": "Bảng chữ cái (Кириллица)",
            "explanation": "Bạn cần nhập câu trả lời bằng chữ cái Cyrillic tiếng Nga.",
        })
        score = 0
    elif score < 90 and reference_russian:
        errors.append({
            "wrong_part": user_russian,
            "correction": reference_russian,
            "error_type": "Đối chiếu cấu trúc & Biến cách",
            "explanation": "Bản dịch có điểm khác biệt so với câu mẫu chuẩn. Hãy kiểm tra lại đuôi cách (падежи), chia động từ và trật tự từ.",
        })

    return {
        "score": score,
        "is_correct": score >= 85,
        "corrected_russian": reference_russian or user_russian,
        "errors": errors,
        "feedback": (
            "Chính xác! Câu tiếng Nga của bạn rất sát với mẫu chuẩn."
            if score >= 85
            else "Đã đối chiếu với câu mẫu chuẩn (chế độ ngoại tuyến). Hãy xem phần sửa lỗi và gợi ý bên dưới."
        ),
        "alternative_translations": [reference_russian] if reference_russian else [],
        "sources": sources_meta,
        "model": "rule-similarity-fallback",
        "fallback": True,
    }


def check_russian_translation(
    vietnamese_prompt: str,
    user_russian: str,
    level: str = "all",
    reference_russian: str = "",
) -> Dict[str, Any]:
    """
    Kiểm tra bản dịch tiếng Nga của người dùng, phát hiện lỗi ngữ pháp và đề xuất sửa lỗi.
    """
    vn = (vietnamese_prompt or "").strip()
    usr = (user_russian or "").strip()

    if not vn or not usr:
        return {
            "score": 0,
            "is_correct": False,
            "corrected_russian": reference_russian,
            "errors": [{
                "wrong_part": usr or "(trống)",
                "correction": reference_russian or "(cần nhập câu tiếng Nga)",
                "error_type": "Thiếu nội dung",
                "explanation": "Vui lòng nhập bản dịch tiếng Nga trước khi kiểm tra.",
            }],
            "feedback": "Bạn chưa nhập câu tiếng Nga để kiểm tra.",
            "alternative_translations": [],
            "sources": [],
        }

    # Truy xuất ngữ liệu ngữ pháp từ Vector DB (Ngôn ngữ Nga 🇷🇺 & docs/)
    db = get_vector_db()
    hits = db.search(f"{vn} {usr} ngữ pháp cách chia động từ", top_k=4, level=level)
    sources_meta = [
        {"source": h["source"], "level": h["level"], "page": h["page"], "score": h["score"]}
        for h in hits
    ]
    rag_context = "\n\n".join(
        f"[{i+1}] {h['source']} (p.{h['page']}): {h['text'][:450]}"
        for i, h in enumerate(hits)
    )

    system_prompt = (
        "Bạn là Giám khảo & Giáo viên Tiếng Nga bản xứ chuyên chấm bài dịch Việt -> Nga (chuẩn TRKI A1 - C1).\n"
        "Hãy kiểm tra thật kỹ các lỗi ngữ pháp tiếng Nga trong câu của người học:\n"
        "- Sai Cách (Падежи 1-6) hoặc sai giới từ đi kèm (в/на, к/от, с/из...)\n"
        "- Sai Giống (đực/cái/trung) hoặc Số (ít/nhiều)\n"
        "- Sai chia động từ theo ngôi/thì hoặc sai Thể động từ (НСВ/СВ)\n"
        "- Sai Động từ chuyển động (1 chiều vs đa chiều, tiền tố)\n"
        "- Sai chính tả, dấu mềm/cứng hoặc trật tự từ.\n\n"
        "BẮT BUỘC trả về DUY NHẤT một JSON object hợp lệ (không kèm văn bản thừa ngoài JSON) với cấu trúc:\n"
        "{\n"
        '  "score": <số nguyên 0-100>,\n'
        '  "is_correct": <true nếu đúng hoặc chấp nhận được tự nhiên, false nếu có lỗi>,\n'
        '  "corrected_russian": "<câu tiếng Nga chuẩn xác nhất>",\n'
        '  "errors": [\n'
        '    {"wrong_part": "<từ/cụm sai>", "correction": "<sửa thành>", "error_type": "<loại lỗi>", "explanation": "<giải thích ngắn gọn bằng tiếng Việt>"}\n'
        "  ],\n"
        '  "feedback": "<nhận xét tổng quan ngắn gọn, khích lệ bằng tiếng Việt>",\n'
        '  "alternative_translations": ["<cách diễn đạt tự nhiên khác nếu có>"]\n'
        "}"
    )

    user_prompt = (
        f"CẤP ĐỘ: {level}\n"
        f"CÂU TIẾNG VIỆT MẪU: {vn}\n"
        f"CÂU THAM CHIẾU CHUẨN: {reference_russian or '(tự đánh giá chuẩn TRKI)'}\n"
        f"BẢN DỊCH CỦA NGƯỜI HỌC: {usr}\n\n"
        f"NGỮ LIỆU NGỮ PHÁP THAM CHIẾU TỪ VECTOR DB:\n{rag_context}"
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    try:
        raw_reply = invoke_llm(messages, max_tokens=900, temperature=0.2)
        parsed = _extract_json_block(raw_reply)
        if not parsed:
            raise ValueError("LLM did not return valid JSON")

        score = int(parsed.get("score", 0))
        score = max(0, min(100, score))
        errors = parsed.get("errors") if isinstance(parsed.get("errors"), list) else []
        is_correct = bool(parsed.get("is_correct", score >= 85 and len(errors) == 0))
        corrected = str(parsed.get("corrected_russian") or reference_russian or usr).strip()
        feedback = str(parsed.get("feedback") or "").strip()
        alts = parsed.get("alternative_translations")
        if not isinstance(alts, list):
            alts = []

        return {
            "score": score,
            "is_correct": is_correct,
            "corrected_russian": corrected,
            "errors": errors,
            "feedback": feedback,
            "alternative_translations": [str(a) for a in alts if a],
            "sources": sources_meta,
            "model": MODEL_NAME,
            "fallback": False,
        }
    except Exception as exc:
        res = _offline_grammar_fallback(vn, usr, reference_russian, sources_meta)
        res["error"] = str(exc)
        return res


if __name__ == "__main__":
    p = generate_random_prompt("A1")
    print("Prompt:", p["vietnamese"])
    res = check_russian_translation(p["vietnamese"], "Сейчас мой друг жить в Москва.", p["level"], p["reference_russian"])
    print(json.dumps(res, ensure_ascii=False, indent=2))

