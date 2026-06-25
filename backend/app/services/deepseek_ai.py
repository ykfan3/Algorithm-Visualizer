from __future__ import annotations

# DeepSeek AI 服务模块。
# DeepSeek API 由后端代理调用，前端不直接暴露 API Key。
# 请求中会组合当前算法、输入数据、当前步骤和用户问题，使 AI 回答尽量贴合当前算法执行上下文。
# AI 提示词由组长于凯帆结合学习反馈场景调试，开发过程中借助 Codex 辅助整理初稿后人工修改。

import json
import os
import urllib.error
import urllib.request
from typing import Any


DEFAULT_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-v4-flash"


def is_deepseek_configured() -> bool:
    return bool(os.getenv("DEEPSEEK_API_KEY"))


def ask_deepseek(context: dict[str, Any]) -> dict[str, Any]:
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise ValueError("DeepSeek API key is not configured. Set DEEPSEEK_API_KEY and restart the backend.")

    base_url = os.getenv("DEEPSEEK_BASE_URL", DEFAULT_BASE_URL).rstrip("/")
    model = os.getenv("DEEPSEEK_MODEL", DEFAULT_MODEL)
    question = str(context.get("question") or "").strip() or "请解释当前算法执行步骤。"

    messages = [
        {
            "role": "system",
            "content": (
                "你是算法过程可视化系统中的教学助手。"
                "请用中文回答，重点解释当前算法步骤、变量状态、伪代码和源代码之间的对应关系。"
                "不要执行用户代码，不要提供与当前算法无关的长篇内容。"
                "回答应简洁、适合课程演示。"
            ),
        },
        {
            "role": "user",
            "content": build_prompt(context, question),
        },
    ]

    body = {
        "model": model,
        "messages": messages,
        "temperature": 0.2,
        "stream": False,
    }

    request = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="ignore")
        raise ValueError(f"DeepSeek request failed ({exc.code}): {detail[:400]}") from exc
    except urllib.error.URLError as exc:
        raise ValueError(f"Cannot connect to DeepSeek: {exc.reason}") from exc
    except TimeoutError as exc:
        raise ValueError("DeepSeek request timed out.") from exc

    choices = data.get("choices") or []
    if not choices:
        raise ValueError("DeepSeek returned an empty response.")

    message = choices[0].get("message") or {}
    answer = str(message.get("content") or "").strip()
    if not answer:
        raise ValueError("DeepSeek returned an empty answer.")

    return {
        "answer": answer,
        "model": model,
        "configured": True,
    }


def build_prompt(context: dict[str, Any], question: str) -> str:
    safe_context = {
        "algorithmId": context.get("algorithmId"),
        "algorithmName": context.get("algorithmName"),
        "input": context.get("input"),
        "currentStep": context.get("currentStep"),
    }
    return (
        "用户正在查看一个算法过程可视化工作台。\n"
        f"用户问题：{question}\n\n"
        "当前上下文如下：\n"
        f"{truncate_json(safe_context)}\n\n"
        "请围绕当前步骤解释算法为什么这样执行，并指出下一步通常会发生什么。"
    )


def truncate_json(value: Any, limit: int = 6000) -> str:
    text = json.dumps(value, ensure_ascii=False, indent=2)
    if len(text) <= limit:
        return text
    return f"{text[:limit]}\n...（上下文已截断）"

