# 用户认证路由。
# 系统通过登录 token 区分不同用户，执行记录、AI 问答记录和学习记录
# 都会关联到当前登录用户。登录和历史记录联调由组长于凯帆负责。
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from ..services.auth import (
    authenticate_user,
    create_session,
    create_user,
    delete_session,
    get_bearer_token,
    get_user_from_request,
)

router = APIRouter(prefix="/auth", tags=["auth"])


class AuthRequest(BaseModel):
    username: str
    password: str


@router.post("/register")
def register(request: AuthRequest) -> dict[str, Any]:
    try:
        user = create_user(request.username, request.password)
        token = create_session(user["id"])
        return {"user": user, "token": token}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/login")
def login(request: AuthRequest) -> dict[str, Any]:
    try:
        user = authenticate_user(request.username, request.password)
        token = create_session(user["id"])
        return {"user": user, "token": token}
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


@router.get("/me")
def me(http_request: Request) -> dict[str, Any]:
    user = get_user_from_request(http_request)
    if not user:
        raise HTTPException(status_code=401, detail="未登录。")
    return {"user": user}


@router.post("/logout")
def logout(http_request: Request) -> dict[str, str]:
    token = get_bearer_token(http_request)
    if token:
        delete_session(token)
    return {"status": "ok"}
