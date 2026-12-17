import time
import urllib.request
import urllib.error
import ssl
import json
from datetime import datetime
import os,sys
import requests
from http.server import SimpleHTTPRequestHandler
from pathlib import Path
import re
from uuid import uuid4


CURRENT = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT, "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
print(f"PROJECT_ROOT: {PROJECT_ROOT}")
AGENT = os.path.join(PROJECT_ROOT, "Agents")
if AGENT not in sys.path:
    sys.path.insert(0, AGENT)

PORT = int(os.environ.get("PORT", 8080))
url_check = [
    f"http://127.0.0.1:{PORT}/"
]

def connnection_status(url):
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return True
        else:
            return False
    except requests.exceptions.RequestException:
        return False
    
def check_port(port):
    url = f"http://127.0.0.1:{port}/"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return True
        else:
            return False
    except requests.exceptions.RequestException:
        return False

def check_agent():
    try:
        from Agents.agent_supporter import run_supporter_agent as _sup
        from Agents.agent_writing_practice import (
            check_russian_translation as _chk,
            generate_random_prompt as _rnd,
        )
        return True
    except Exception as exc:
        print(f"Error importing agents: {exc}")
        return False

def check_agent_quouta(timeout: int = 15) -> dict:
    """
    Kiểm tra trạng thái hoạt động và quota/rate-limit của model Agent (Nemotron Super)
    trên NVIDIA NIM API bằng một request tối thiểu (max_tokens=1).
    """
    try:
        from Agents.agent_supporter import MODEL_NAME, _get_nvidia_api_key

        api_key = _get_nvidia_api_key()
        if not api_key:
            return {
                "available": False,
                "model": MODEL_NAME,
                "status_code": None,
                "status": "missing_api_key",
                "message": "Không tìm thấy NVIDIA_API_KEY.",
            }

        url = "https://integrate.api.nvidia.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": MODEL_NAME,
            "messages": [{"role": "user", "content": "ping"}],
            "max_tokens": 1,
            "temperature": 0.0,
            "chat_template_kwargs": {"enable_thinking": False},
        }

        start_time = time.perf_counter()
        response = requests.post(url, headers=headers, json=payload, timeout=timeout)
        latency_ms = round((time.perf_counter() - start_time) * 1000, 2)

        rate_headers = {
            k: v
            for k, v in response.headers.items()
            if any(
                key in k.lower()
                for key in ("ratelimit", "quota", "remain", "reset", "retry-after", "nvcf-")
            )
        }

        if response.status_code == 200:
            body = response.json()
            return {
                "available": True,
                "model": MODEL_NAME,
                "status_code": 200,
                "status": "ok",
                "latency_ms": latency_ms,
                "usage": body.get("usage", {}),
                "headers": rate_headers,
                "message": "Model Nemotron Super hoạt động bình thường, còn quota.",
            }

        if response.status_code == 429:
            status_label = "rate_limited_or_quota_exceeded"
            msg = "Vượt quá giới hạn tần suất (Rate Limit) hoặc hết quota tạm thời."
        elif response.status_code == 402:
            status_label = "out_of_credits"
            msg = "Tài khoản NVIDIA NIM đã hết credit/quota."
        elif response.status_code in (401, 403):
            status_label = "unauthorized"
            msg = "NVIDIA_API_KEY không hợp lệ hoặc bị thu hồi quyền truy cập."
        else:
            status_label = "error"
            msg = f"Lỗi API ({response.status_code}): {response.text[:250]}"

        return {
            "available": False,
            "model": MODEL_NAME,
            "status_code": response.status_code,
            "status": status_label,
            "latency_ms": latency_ms,
            "headers": rate_headers,
            "message": msg,
        }
    except Exception as error:
        print(f"Error checking agent quota: {error}")
        return {
            "available": False,
            "model": "nvidia/nemotron-3.5-super-vl-120b-a12b",
            "status_code": None,
            "status": "exception",
            "message": str(error),
        }



def _append_troubleshoot_log(report: dict) -> None:
    """Ghi nhật ký kiểm tra hệ thống vào utils/logs/troubleshoot_history.jsonl."""
    try:
        logs_dir = os.path.join(PROJECT_ROOT, "utils", "logs")
        os.makedirs(logs_dir, exist_ok=True)
        log_path = os.path.join(logs_dir, "troubleshoot_history.jsonl")
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(report, ensure_ascii=False) + "\n")
    except Exception:
        pass


def run_full_diagnostics(port: int = PORT, check_quota: bool = False) -> dict:
    """
    Chạy chẩn đoán toàn diện hệ thống (Web Port, Agents, Vector DB, Upload Dir, Nemotron Quota)
    và lưu log vào utils/logs/.
    """
    from vector_db import get_vector_db

    port_ok = check_port(port)
    agents_ok = check_agent()
    try:
        vdb_stats = get_vector_db().get_stats()
    except Exception as exc:
        vdb_stats = {"loaded": False, "error": str(exc)}

    upload_dir = os.path.join(PROJECT_ROOT, "Ngôn ngữ Nga 🇷🇺", "Tai_lieu_hoc_thuat")
    quota_info = check_agent_quouta() if check_quota else {
        "available": None,
        "model": "nvidia/nemotron-3.5-super-vl-120b-a12b",
        "status": "not_checked",
        "message": "Nhấn 'Kiểm tra Quota AI' để ping trực tiếp model Nemotron Super.",
    }

    report = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "server_port": port,
        "port_online": port_ok,
        "agents_import_ok": agents_ok,
        "vector_db": vdb_stats,
        "upload_dir_exists": os.path.isdir(upload_dir),
        "quota": quota_info,
    }
    _append_troubleshoot_log(report)
    return report


if __name__ == "__main__":
    for url in url_check:
        status = connnection_status(url)
        if status:
            print(f"Connection to {url} is successful.")
        else:
            print(f"Connection to {url} failed.")
    
    agent_quoute = check_agent()
    print(f"Agent import status: {'Successful' if agent_quoute else 'Failed'}")

    quota_result = check_agent_quouta()
    print("Agent quota check:", json.dumps(quota_result, ensure_ascii=False, indent=2))