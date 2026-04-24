from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, questions, evaluation, stats
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.db.database import init_db, close_db


@asynccontextmanager
async def lifespan(app: FastAPI) -> Any:
    """
    应用生命周期管理

    在应用启动时初始化数据库，在应用关闭时清理资源。
    """
    await init_db()
    yield
    await close_db()


def create_app() -> FastAPI:
    """
    创建并配置 FastAPI 应用

    Returns:
        FastAPI: 配置好的应用实例
    """
    app = FastAPI(
        title="英语翻译学习 API",
        description="AI驱动的智能翻译学习平台后端服务",
        version="1.0.0",
        lifespan=lifespan
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
    app.include_router(questions.router, prefix="/api/questions", tags=["题目"])
    app.include_router(evaluation.router, prefix="/api/evaluation", tags=["评测"])
    app.include_router(stats.router, prefix="/api/stats", tags=["统计"])

    return app


app = create_app()


@app.get("/api/health")
async def health_check() -> dict[str, str]:
    """健康检查端点"""
    return {"status": "ok", "message": "服务运行正常"}


@app.get("/")
async def root() -> dict[str, str]:
    """根端点"""
    return {
        "name": "英语翻译学习 API",
        "version": "1.0.0",
        "docs": "/docs"
    }
