# -*- coding: utf-8 -*-
"""
Russian Language Supporter Agent (Chatbot hỗ trợ tiếng Nga & Tra từ điển Nga-Việt)
Refactored from agent_supporter.py to use:
  - Local Vector DB (Agents/vector_db.py) indexed from Ngôn ngữ Nga 🇷🇺/ and docs/
  - NVIDIA NIM LLM (ChatNVIDIA / OpenAI fallback)
"""
import json
import os
import sys
from typing import Any, Dict, List, Optional

try:
    from langchain_nvidia_ai_endpoints import ChatNVIDIA
except ImportError:
    ChatNVIDIA = None

AGENTS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(AGENTS_DIR, ".."))
if AGENTS_DIR not in sys.path:
    sys.path.insert(0, AGENTS_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from vector_db import get_vector_db

MODEL_NAME = os.environ.get("MODELS", "nvidia/nemotron-3.5-super-vl-120b-a12b")




# Từ điển nhanh cục bộ (hỗ trợ tra cứu tức thì & fallback khi offline)
LOCAL_DICTIONARY: List[Dict[str, str]] = [
    {"ru": "здравствуйте", "stress": "здра́вствуйте", "ipa": "[здра́ствуйт'э]", "pos": "Từ chào hỏi", "vn": "Xin chào (trang trọng, lịch sự)", "ex": "Здравствуйте, Иван Петрович!"},
    {"ru": "привет", "stress": "приве́т", "ipa": "[прив'э́т]", "pos": "Từ chào hỏi", "vn": "Chào (thân mật, bạn bè)", "ex": "Привет! Как дела?"},
    {"ru": "спасибо", "stress": "спаси́бо", "ipa": "[спаси́ба]", "pos": "Từ cảm thán", "vn": "Cảm ơn", "ex": "Большое спасибо за помощь!"},
    {"ru": "пожалуйста", "stress": "пожа́луйста", "ipa": "[пажа́луста]", "pos": "Từ lịch sự", "vn": "Làm ơn / Không có gì (đáp lại lời cảm ơn)", "ex": "Скажите, пожалуйста, где метро?"},
    {"ru": "книга", "stress": "кни́га", "ipa": "[кни́га]", "pos": "Danh từ (giống cái)", "vn": "Quyển sách", "ex": "Я читаю интересную книгу."},
    {"ru": "университет", "stress": "университе́т", "ipa": "[унивирсит'э́т]", "pos": "Danh từ (giống đực)", "vn": "Trường đại học", "ex": "Мой брат учится в университете."},
    {"ru": "студент", "stress": "студе́нт", "ipa": "[студ'э́нт]", "pos": "Danh từ (giống đực)", "vn": "Sinh viên nam", "ex": "Этот студент хорошо говорит по-русски."},
    {"ru": "друг", "stress": "друг", "ipa": "[друк]", "pos": "Danh từ (giống đực, số nhiều: друзья́)", "vn": "Người bạn thân", "ex": "Мы с другом идём в кино."},
    {"ru": "время", "stress": "вре́мя", "ipa": "[вр'э́м'а]", "pos": "Danh từ (giống trung, bất quy tắc -мя)", "vn": "Thời gian", "ex": "У меня сейчас нет времени."},
    {"ru": "работать", "stress": "рабо́тать", "ipa": "[рабо́тат']", "pos": "Động từ (НСВ, nhóm I)", "vn": "Làm việc", "ex": "Мой отец работает врачом."},
    {"ru": "читать", "stress": "чита́ть", "ipa": "[чита́т']", "pos": "Động từ (НСВ -> СВ: прочита́ть)", "vn": "Đọc", "ex": "Каждый вечер я читаю газету."},
    {"ru": "писать", "stress": "писа́ть", "ipa": "[писа́т']", "pos": "Động từ (НСВ -> СВ: написа́ть)", "vn": "Viết", "ex": "Она пишет письмо другу."},
    {"ru": "говорить", "stress": "говори́ть", "ipa": "[гавари́т']", "pos": "Động từ (НСВ -> СВ: сказа́ть)", "vn": "Nói, nói chuyện", "ex": "Мы говорим о русском языке."},
    {"ru": "идти", "stress": "идти́", "ipa": "[итти́]", "pos": "Động từ chuyển động 1 chiều (đi bộ)", "vn": "Đi bộ (đang đi theo 1 hướng)", "ex": "Сейчас я иду в библиотеку."},
    {"ru": "ходить", "stress": "ходи́ть", "ipa": "[хади́т']", "pos": "Động từ chuyển động đa chiều (đi bộ)", "vn": "Đi bộ (thường xuyên, khứ hồi)", "ex": "Вчера мы ходили в театр."},
    {"ru": "ехать", "stress": "е́хать", "ipa": "[йэ́хат']", "pos": "Động từ chuyển động 1 chiều (đi xe)", "vn": "Đi bằng phương tiện (đang đi)", "ex": "Поезд едет в Москву."},
    {"ru": "ездить", "stress": "е́здить", "ipa": "[йэ́здит']", "pos": "Động từ chuyển động đa chiều (đi xe)", "vn": "Đi bằng phương tiện (thường xuyên/khứ hồi)", "ex": "Летом мы часто ездим на море."},
    {"ru": "хорошо", "stress": "хорошо́", "ipa": "[харашо́]", "pos": "Phó từ", "vn": "Tốt, giỏi, được", "ex": "Всё будет хорошо!"},
    {"ru": "любить", "stress": "люби́ть", "ipa": "[л'уби́т']", "pos": "Động từ (НСВ, nhóm II)", "vn": "Yêu, thích (+ Cách 4)", "ex": "Я очень люблю русскую музыку."},
    {"ru": "город", "stress": "го́род", "ipa": "[го́рат]", "pos": "Danh từ (giống đực, số nhiều: города́)", "vn": "Thành phố", "ex": "Москва — очень красивый город."},
    {"ru": "семья", "stress": "семья́", "ipa": "[с'им'йа́]", "pos": "Danh từ (giống cái)", "vn": "Gia đình", "ex": "У меня большая и дружная семья."},
    {"ru": "библиотека", "stress": "библиоте́ка", "ipa": "[библиат'э́ка]", "pos": "Danh từ (giống cái)", "vn": "Thư viện", "ex": "Студенты занимаются в библиотеке."},
]

SYSTEM_INSTRUCTION_CHAT = (
    "Bạn là Trợ lý AI Chuyên gia Tiếng Nga của hệ thống Học Tiếng Nga Toàn Diện (chuẩn TRKI A1 - C1).\n"
    "NHIỆM VỤ:\n"
    "1. Giải đáp chính xác các thắc mắc về ngữ pháp (6 cách, thể động từ НСВ/СВ, động từ chuyển động, phân từ, trạng từ động từ), "
    "phát âm, trọng âm, từ vựng và văn hóa giao tiếp tiếng Nga.\n"
    "2. Ưu tiên tham chiếu thông tin thực tế từ NGỮ LIỆU VECTOR DB (trích xuất từ thư mục Ngôn ngữ Nga 🇷🇺 và docs/) được cung cấp.\n"
    "3. Trả lời bằng tiếng Việt rõ ràng, súc tích, có ví dụ tiếng Nga kèm dấu trọng âm (ví dụ: молоко́) và nghĩa tiếng Việt.\n"
    "4. Nếu câu hỏi không liên quan đến học tiếng Nga, từ chối lịch sự trong 1 câu ngắn."
)

SYSTEM_INSTRUCTION_DICT = (
    "Bạn là Từ điển Tiếng Nga Chuyên Sâu (Nga - Việt & Việt - Nga).\n"
    "Khi người dùng nhập một từ hoặc cụm từ (tiếng Nga hoặc tiếng Việt), hãy trả về mục từ điển chuẩn xác gồm:\n"
    "- **Từ tiếng Nga** (kèm dấu trọng âm) & **Phiên âm** `[IPA / cách đọc]`\n"
    "- **Từ loại & Đặc điểm ngữ pháp** (giống đực/cái/trung, số nhiều bất quy tắc nếu có; hoặc thể НСВ/СВ, nhóm chia động từ, cách đi kèm)\n"
    "- **Nghĩa tiếng Việt** đầy đủ và ngắn gọn\n"
    "- **Ví dụ minh họa** (1-2 câu song ngữ Nga - Việt)\n"
    "Tham chiếu thêm ngữ liệu từ VECTOR DB nếu có. Trình bày gọn gàng, dễ đọc."
)


def _get_nvidia_api_key() -> str:
    return os.getenv(
        "NVIDIA_API_KEY",
        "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",
    )


def _get_nvidia_client(max_tokens: int = 1024, temperature: float = 0.3):
    if ChatNVIDIA is None:
        return None
    client = ChatNVIDIA(
        base_url="https://integrate.api.nvidia.com/v1",
        model=MODEL_NAME,
        api_key=_get_nvidia_api_key(),
        temperature=temperature,
        top_p=0.9,
        max_completion_tokens=max_tokens,
        seed=42,
    )
    return client.bind(**{"chat_template_kwargs": {"enable_thinking": False}})


def _get_openai_fallback_client():
    from openai import OpenAI

    return OpenAI(
        base_url="https://integrate.api.nvidia.com/v1",
        api_key=_get_nvidia_api_key(),
    )


def invoke_llm(messages: list, max_tokens: int = 1024, temperature: float = 0.3) -> str:
    """Shared LLM invocation helper with ChatNVIDIA primary and OpenAI fallback."""
    client = _get_nvidia_client(max_tokens=max_tokens, temperature=temperature)
    if client is not None:
        response = client.invoke(messages)
        return response.content if isinstance(response.content, str) else str(response.content)

    openai_client = _get_openai_fallback_client()
    completion = openai_client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=temperature,
        top_p=0.9,
        max_tokens=max_tokens,
        seed=42,
        extra_body={"chat_template_kwargs": {"enable_thinking": False}},
    )
    return (completion.choices[0].message.content or "") if completion.choices else ""


def lookup_local_dictionary(query: str) -> Optional[Dict[str, str]]:
    q = (query or "").strip().lower()
    if not q:
        return None
    for entry in LOCAL_DICTIONARY:
        if entry["ru"] == q or q in entry["vn"].lower():
            return entry
    for entry in LOCAL_DICTIONARY:
        if q in entry["ru"] or entry["ru"] in q:
            return entry
    return None


def _format_rag_context(hits: List[Dict[str, Any]]) -> str:
    if not hits:
        return "Không có đoạn trích trực tiếp."
    parts = []
    for idx, h in enumerate(hits, 1):
        parts.append(
            f"[{idx}] Nguồn: {h['source']} (Cấp độ: {h['level']}, Trang/Mục: {h['page']}, Độ khớp: {h['score']})\n"
            f"{h['text']}"
        )
    return "\n\n---\n\n".join(parts)


def run_supporter_agent(
    message: str,
    mode: str = "chat",
    history: Optional[List[Dict[str, str]]] = None,
    level: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Thực thi Agent hỗ trợ tiếng Nga & tra từ điển.
    mode: 'chat' | 'dictionary'
    """
    user_msg = (message or "").strip()
    if not user_msg:
        return {
            "reply": "Vui lòng nhập câu hỏi tiếng Nga hoặc từ cần tra cứu.",
            "sources": [],
            "dictionary_entry": None,
            "mode": mode,
            "model": MODEL_NAME,
        }

    # 1. Truy xuất ngữ liệu từ Vector DB (Ngôn ngữ Nga 🇷🇺/ & docs/)
    db = get_vector_db()
    search_query = f"Từ điển nghĩa tiếng Nga {user_msg}" if mode == "dictionary" else user_msg
    hits = db.search(search_query, top_k=4, level=level)
    rag_context = _format_rag_context(hits)

    # 2. Kiểm tra từ điển cục bộ
    local_entry = lookup_local_dictionary(user_msg)
    local_hint = ""
    if local_entry:
        local_hint = (
            f"\nTHAM CHIẾU TỪ ĐIỂN CỤC BỘ:\n"
            f"- Từ: {local_entry['stress']} {local_entry['ipa']} ({local_entry['pos']})\n"
            f"- Nghĩa: {local_entry['vn']}\n"
            f"- Ví dụ: {local_entry['ex']}\n"
        )

    system_prompt = SYSTEM_INSTRUCTION_DICT if mode == "dictionary" else SYSTEM_INSTRUCTION_CHAT
    messages: List[Dict[str, Any]] = [{"role": "system", "content": system_prompt}]

    if history:
        for turn in history[-6:]:
            role = turn.get("role", "user")
            content = (turn.get("content") or "").strip()
            if role in ("user", "assistant") and content:
                messages.append({"role": role, "content": content})

    user_prompt = (
        f"YÊU CẦU CỦA NGƯỜI HỌC ({'TRA TỪ ĐIỂN' if mode == 'dictionary' else 'HỎI ĐÁP TIẾNG NGA'}):\n"
        f"{user_msg}\n"
        f"{local_hint}\n"
        f"NGỮ LIỆU THAM CHIẾU TỪ VECTOR DB (Ngôn ngữ Nga 🇷🇺 & docs/):\n"
        f"{rag_context}"
    )
    messages.append({"role": "user", "content": user_prompt})

    sources_meta = [
        {"source": h["source"], "level": h["level"], "page": h["page"], "score": h["score"]}
        for h in hits
    ]

    try:
        reply = invoke_llm(messages, max_tokens=900, temperature=0.3).strip()
        if not reply:
            raise ValueError("Empty LLM response")
        return {
            "reply": reply,
            "sources": sources_meta,
            "dictionary_entry": local_entry,
            "mode": mode,
            "model": MODEL_NAME,
            "fallback": False,
        }
    except Exception as exc:
        # Offline / API fallback using local dictionary + Vector DB
        fallback_parts = []
        if local_entry:
            fallback_parts.append(
                f"📖 **{local_entry['stress']}** `{local_entry['ipa']}` (*{local_entry['pos']}*)\n"
                f"**Nghĩa:** {local_entry['vn']}\n"
                f"**Ví dụ:** _{local_entry['ex']}_"
            )
        if hits:
            fallback_parts.append("📚 **Tài liệu liên quan từ kho Ngôn ngữ Nga 🇷🇺:**")
            for h in hits[:2]:
                snippet = h["text"][:320].replace("\n", " ")
                fallback_parts.append(f"- **{h['source']}** (Trang {h['page']}): {snippet}...")
        if not fallback_parts:
            fallback_parts.append(
                "Hiện chưa kết nối được tới máy chủ AI và chưa tìm thấy mục khớp trực tiếp. "
                "Vui lòng thử lại với từ khóa ngữ pháp tiếng Nga cụ thể hơn (ví dụ: Cách 6, Thể động từ, идти)."
            )
        return {
            "reply": "\n\n".join(fallback_parts),
            "sources": sources_meta,
            "dictionary_entry": local_entry,
            "mode": mode,
            "model": "vector-db-fallback",
            "fallback": True,
            "error": str(exc),
        }


# Alias tương thích ngược
def run_agent(message: str, mode: str = "chat", history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
    return run_supporter_agent(message=message, mode=mode, history=history)


if __name__ == "__main__":
    print("=== Test Chat ===")
    res1 = run_supporter_agent("Cách 6 tiếng Nga dùng khi nào?", mode="chat")
    print(res1["reply"][:400])
    print("Sources:", res1["sources"])
    print("\n=== Test Dictionary ===")
    res2 = run_supporter_agent("университет", mode="dictionary")
    print(res2["reply"][:400])
