# 历史记录路由。
# 用于查询当前用户保存的算法执行记录和 AI 问答记录。
# 前端历史记录弹窗通过这些接口展示用户学习过程。
from typing import Any

from fastapi import APIRouter, HTTPException, Request

from ..services.auth import get_user_from_request
from ..services.records import list_ai_chat_records, list_execution_records

router = APIRouter(prefix="/records", tags=["records"])


def require_user(http_request: Request) -> dict[str, Any]:
    user = get_user_from_request(http_request)
    if not user:
        raise HTTPException(status_code=401, detail="请先登录。")
    return user


@router.get("/executions")
def executions(http_request: Request) -> dict[str, Any]:
    user = require_user(http_request)
    return {"items": list_execution_records(user["id"])}


@router.get("/ai-chats")
def ai_chats(http_request: Request) -> dict[str, Any]:
    user = require_user(http_request)
    return {"items": list_ai_chat_records(user["id"])}
