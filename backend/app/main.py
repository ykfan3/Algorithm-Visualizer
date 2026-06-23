from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import init_db

from .routers.ai import router as ai_router
from .routers.auth import router as auth_router
from .routers.algorithms import router as algorithms_router
from .routers.records import router as records_router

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


