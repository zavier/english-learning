from contextlib import asynccontextmanager
from typing import AsyncGenerator, Any, Optional, TypeVar

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncEngine,
    AsyncSession,
    async_sessionmaker
)
from sqlalchemy.orm import declarative_base
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.core.exceptions import DatabaseError, logger

T = TypeVar("T")

Base = declarative_base()

_engine: Optional[AsyncEngine] = None
_async_session: Optional[async_sessionmaker[AsyncSession]] = None


def get_engine() -> AsyncEngine:
    """获取数据库引擎（单例模式）"""
    global _engine

    if _engine is None:
        try:
            _engine = create_async_engine(
                settings.database_url,
                echo=not settings.is_production,
                future=True,
                pool_pre_ping=True,
                connect_args={
                    "check_same_thread": False
                } if "sqlite" in settings.database_url else {}
            )
            logger.info(f"Database engine created: {settings.database_url}")
        except SQLAlchemyError as e:
            raise DatabaseError("无法创建数据库连接", original_error=e)

    return _engine


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """获取会话工厂（单例模式）"""
    global _async_session

    if _async_session is None:
        engine = get_engine()
        _async_session = async_sessionmaker(
            engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False
        )

    return _async_session


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    依赖注入：获取数据库会话

    用法示例：
        @app.get("/items")
        async def get_items(db: AsyncSession = Depends(get_db)):
            ...
    """
    session_factory = get_session_factory()

    async with session_factory() as session:
        try:
            yield session
            await session.commit()
        except SQLAlchemyError as e:
            await session.rollback()
            logger.error(f"Database operation failed: {e}")
            raise DatabaseError("数据库操作失败", original_error=e)
        finally:
            await session.close()


@asynccontextmanager
async def get_db_context() -> AsyncGenerator[AsyncSession, None]:
    """
    上下文管理器：获取数据库会话（用于非路由场景）

    用法示例：
        async with get_db_context() as db:
            result = await db.execute(select(User))
            ...
    """
    session_factory = get_session_factory()

    async with session_factory() as session:
        try:
            yield session
            await session.commit()
        except SQLAlchemyError as e:
            await session.rollback()
            logger.error(f"Database operation failed: {e}")
            raise DatabaseError("数据库操作失败", original_error=e)
        finally:
            await session.close()


async def init_db() -> None:
    """初始化数据库表"""
    engine = get_engine()

    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables initialized successfully")
    except SQLAlchemyError as e:
        raise DatabaseError("无法初始化数据库表", original_error=e)


async def close_db() -> None:
    """关闭数据库连接"""
    global _engine, _async_session

    if _engine is not None:
        await _engine.dispose()
        _engine = None
        _async_session = None
        logger.info("Database connections closed")


def __getattr__(name: str) -> Any:
    """
    延迟初始化模块属性

    用于向后兼容：
    - engine: 数据库引擎
    """
    if name == "engine":
        return get_engine()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
