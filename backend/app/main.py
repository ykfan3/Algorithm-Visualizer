# 后端应用入口。
# 本系统采用前后端分离架构：前端负责页面展示、用户交互和算法可视化；
# 后端负责算法步骤生成、输入校验、用户认证、数据库持久化以及 DeepSeek AI 请求代理。
#
# 课程设计中系统不是在线代码编辑器，也不执行用户任意代码。
# 后端只根据内置算法模板生成标准化 steps 执行步骤，前端再根据 steps 展示算法过程。
#
# 本入口和路由整合由组长于凯帆负责联调，开发过程中借助 Codex 辅助整理接口结构，
# 最终由小组结合运行结果进行人工审查与测试。
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import init_db

from .routers.ai import router as ai_router
from .routers.auth import router as auth_router
from .routers.algorithms import router as algorithms_router
from .routers.records import router as records_router
from .routers.learning import router as learning_router

app = FastAPI(title="算法过程可视化系统 API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    init_db()


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(auth_router, prefix="/api")
app.include_router(algorithms_router, prefix="/api")
app.include_router(ai_router, prefix="/api")
app.include_router(records_router, prefix="/api")
app.include_router(learning_router, prefix="/api")
