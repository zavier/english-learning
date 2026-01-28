"""
后端测试配置文件和共享 fixtures
"""
import pytest
import pytest_asyncio
import asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

# Test database URL - using in-memory SQLite for tests
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

# Create test async engine (single instance for all tests)
async_test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    future=True
)

test_session = async_sessionmaker(
    async_test_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

Base = declarative_base()


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="session")
async def _setup_database():
    """Setup database tables once per session"""
    # Import models to ensure they're registered
    import app.models.user
    import app.models.question
    async with async_test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


@pytest_asyncio.fixture
async def db_session(_setup_database):
    """Create a fresh database session for each test"""
    async with test_session() as session:
        yield session
        await session.rollback()
        await session.close()


@pytest_asyncio.fixture
async def client(_setup_database):
    """Create test client with database session override"""
    from fastapi import FastAPI
    from fastapi.middleware.cors import CORSMiddleware
    from app.api import auth, questions, evaluation, stats
    from app.core.config import settings
    from app.db.database import get_db

    # 创建测试应用，不使用 lifespan
    app = FastAPI(
        title="英语翻译学习 API (Test)",
        description="测试环境",
        version="1.0.0"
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

    # Override database dependency
    async def override_get_db():
        async with test_session() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def test_user(db_session):
    """Create a test user"""
    from app.models.user import User
    from app.auth.auth import get_password_hash

    user = User(
        email="test@example.com",
        hashed_password=get_password_hash("testpassword123"),
        nickname="TestUser",
        current_elo=1200,
        current_level="intermediate"
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def auth_headers(test_user, client):
    """Get authorization headers for test user"""
    from app.auth.auth import create_access_token

    # 直接创建 token 而不调用登录 API
    token = create_access_token(data={"sub": test_user.id})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def sample_questions():
    """Sample questions for testing"""
    return [
        {
            "id": 1,
            "source": "你好，世界！",
            "target": "Hello, World!",
            "direction": "zh_to_en",
            "difficulty": "intermediate",
            "topic": "daily"
        },
        {
            "id": 2,
            "source": "今天天气很好。",
            "target": "The weather is nice today.",
            "direction": "zh_to_en",
            "difficulty": "beginner",
            "topic": "daily"
        }
    ]
