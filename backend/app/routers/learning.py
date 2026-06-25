from __future__ import annotations

# 学习反馈路由。
# 用于保存用户在交互题中的答案，并根据答题情况生成学习报告。
# 该模块体现系统从“过程展示”扩展到“学习反馈”的功能闭环。

from typing import Any

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from ..services.auth import get_user_from_request
from ..services.learning import get_learning_report, list_learning_records, save_learning_answer

router = APIRouter(prefix="/learning", tags=["learning"])


class LearningAnswerRequest(BaseModel):
    executionRecordId: int | None = None
    algorithmId: str
    stepIndex: int
    questionId: str
    question: str
    userAnswer: str
    correctAnswer: str
    isCorrect: bool
    explanation: str
    knowledgePoint: str


class LearningReportRequest(BaseModel):
    executionRecordId: int


def require_user(http_request: Request) -> dict[str, Any]:
    user = get_user_from_request(http_request)
    if not user:
        raise HTTPException(status_code=401, detail="请先登录。")
    return user


@router.post("/answer")
def answer(request: LearningAnswerRequest, http_request: Request) -> dict[str, Any]:
    user = require_user(http_request)
    record_id = save_learning_answer(user["id"], request.model_dump())
    return {"success": True, "recordId": record_id}


@router.get("/records")
def records(http_request: Request, algorithm_id: str | None = None) -> dict[str, Any]:
    user = require_user(http_request)
    return {"items": list_learning_records(user["id"], algorithm_id=algorithm_id)}


@router.post("/report")
def report(request: LearningReportRequest, http_request: Request) -> dict[str, Any]:
    user = require_user(http_request)
    return get_learning_report(user["id"], request.executionRecordId)
