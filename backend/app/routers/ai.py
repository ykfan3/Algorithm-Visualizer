from typing import Any

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from ..services.auth import get_user_from_request
from ..services.deepseek_ai import ask_deepseek, is_deepseek_configured
from ..services.records import save_ai_chat_record


router = APIRouter(prefix="/ai", tags=["ai"])


class AiAskRequest(BaseModel):
    algorithmId: str | None = None
    algorithmName: str | None = None
    input: Any = None
    currentStep: Any = None
    question: str | None = None


@router.get("/status")
def ai_status() -> dict[str, Any]:
    return {
        "provider": "deepseek",
        "configured": is_deepseek_configured(),
        "model": "deepseek-v4-flash",
    }


@router.post("/ask")
def ask_ai(request: AiAskRequest, http_request: Request) -> dict[str, Any]:
    try:
        response = ask_deepseek(request.model_dump())
        user = get_user_from_request(http_request)
        try:
            save_ai_chat_record(
                user["id"] if user else None,
                request.algorithmId,
                request.question or "请解释当前算法步骤。",
                response["answer"],
                request.currentStep,
            )
        except Exception:
            pass
        return response
    except ValueError as exc:
        message = str(exc)
        status_code = 503 if "not configured" in message or "Cannot connect" in message else 400
        raise HTTPException(status_code=status_code, detail=message) from exc



