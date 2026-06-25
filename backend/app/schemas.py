# 请求模型定义。
# FastAPI 使用这些 Pydantic 模型校验前端请求数据，确保 steps 生成接口收到结构化输入。
from typing import Any

from pydantic import BaseModel


class StepsRequest(BaseModel):
    input: Any
