from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, questions, evaluation, stats
from app.core.config import settings
from app.db.database import engine, Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    from app.db.database import init_db
    await init_db()
    yield
    # Shutdown


app = FastAPI(
    title="英语翻译学习 API",
    description="AI驱动的智能翻译学习平台后端服务",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(questions.router, prefix="/api/questions", tags=["题目"])
app.include_router(evaluation.router, prefix="/api/evaluation", tags=["评测"])
app.include_router(stats.router, prefix="/api/stats", tags=["统计"])


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "message": "服务运行正常"}


@app.get("/")
async def root():
    return {
        "name": "英语翻译学习 API",
        "version": "1.0.0",
        "docs": "/docs"
    }
