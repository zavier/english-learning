"""
题目 API 集成测试
测试题目生成、定级测试、答题提交等功能
"""
import pytest
import pytest_asyncio
from unittest.mock import patch, AsyncMock

from app.models.question import Question


class TestGetTopics:
    """获取主题列表测试"""

    @pytest.mark.asyncio
    async def test_get_topics_success(self, client, auth_headers):
        """测试获取主题列表"""
        response = await client.get(
            "/api/questions/topics",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

        # 验证主题结构
        topic = data[0]
        assert "value" in topic
        assert "label" in topic

    @pytest.mark.asyncio
    async def test_get_topics_without_auth(self, client):
        """测试未登录获取主题"""
        response = await client.get("/api/questions/topics")

        assert response.status_code == 401


class TestGenerateQuestions:
    """题目生成测试"""

    @pytest.mark.asyncio
    async def test_generate_questions_success(self, client, auth_headers):
        """测试成功生成题目"""
        with patch("app.api.questions.ai_service.generate_questions", new_callable=AsyncMock) as mock_generate:
            mock_generate.return_value = [
                {"source": "Hello", "target": "你好"},
                {"source": "World", "target": "世界"}
            ]

            response = await client.get(
                "/api/questions/generate",
                params={"topic": "daily", "difficulty": "intermediate"},
                headers=auth_headers
            )

            assert response.status_code == 200
            data = response.json()
            assert "questions" in data
            assert len(data["questions"]) == 2

    @pytest.mark.asyncio
    async def test_generate_questions_with_direction(self, client, auth_headers):
        """测试指定方向的题目生成"""
        with patch("app.api.questions.ai_service.generate_questions", new_callable=AsyncMock) as mock_generate:
            mock_generate.return_value = [
                {"source": "Hello", "target": "你好"}
            ]

            response = await client.get(
                "/api/questions/generate",
                params={
                    "topic": "daily",
                    "difficulty": "intermediate",
                    "direction": "zh_to_en"
                },
                headers=auth_headers
            )

            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_generate_questions_quota_exceeded(self, client, test_user, auth_headers):
        """测试配额用完"""
        # 设置用户配额为0
        test_user.api_quota = 0
        test_user.api_used = 0

        response = await client.get(
            "/api/questions/generate",
            headers=auth_headers
        )

        assert response.status_code == 403
        assert "配额" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_generate_questions_ai_failure(self, client, auth_headers):
        """测试 AI 生成失败"""
        with patch("app.api.questions.ai_service.generate_questions", new_callable=AsyncMock) as mock_generate:
            mock_generate.return_value = []

            response = await client.get(
                "/api/questions/generate",
                headers=auth_headers
            )

            assert response.status_code == 500
            assert "失败" in response.json()["detail"]


class TestLevelTest:
    """定级测试测试"""

    @pytest.mark.asyncio
    async def test_level_test_success(self, client, auth_headers):
        """测试定级测试成功"""
        with patch("app.api.questions.ai_service.generate_questions", new_callable=AsyncMock) as mock_generate:
            mock_generate.return_value = [{"source": "Test", "target": "测试"}]

            response = await client.get(
                "/api/questions/level-test",
                headers=auth_headers
            )

            assert response.status_code == 200
            data = response.json()
            assert "questions" in data
            assert len(data["questions"]) > 0

    @pytest.mark.asyncio
    async def test_level_test_questions_count(self, client, auth_headers):
        """测试定级测试题目数量"""
        with patch("app.api.questions.ai_service.generate_questions", new_callable=AsyncMock) as mock_generate:
            mock_generate.return_value = [{"source": "Test", "target": "测试"}]

            response = await client.get(
                "/api/questions/level-test",
                headers=auth_headers
            )

            assert response.status_code == 200
            data = response.json()
            # 默认应该返回15题
            assert len(data["questions"]) == 15


class TestSubmitAnswers:
    """提交答案测试"""

    @pytest.mark.asyncio
    async def test_submit_answers_success(self, client, db_session, auth_headers):
        """测试提交答案成功"""
        # 先创建题目
        question = Question(
            user_id=1,
            source="Hello",
            target="你好",
            direction="zh_to_en",
            difficulty="beginner",
            topic="daily",
            is_cached=False
        )
        db_session.add(question)
        await db_session.commit()
        await db_session.refresh(question)

        response = await client.post(
            "/api/questions/submit",
            headers=auth_headers,
            json={
                "submissions": [
                    {
                        "question_id": question.id,
                        "user_answer": "你好",
                        "order": 0
                    }
                ]
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "correct" in data
        assert "accuracy" in data

    @pytest.mark.asyncio
    async def test_submit_answers_incorrect(self, client, db_session, auth_headers):
        """测试提交错误答案"""
        question = Question(
            user_id=1,
            source="Hello",
            target="你好",
            direction="zh_to_en",
            difficulty="beginner",
            topic="daily",
            is_cached=False
        )
        db_session.add(question)
        await db_session.commit()
        await db_session.refresh(question)

        response = await client.post(
            "/api/questions/submit",
            headers=auth_headers,
            json={
                "submissions": [
                    {
                        "question_id": question.id,
                        "user_answer": "错误答案",
                        "order": 0
                    }
                ]
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["correct"] == 0

    @pytest.mark.asyncio
    async def test_submit_answers_level_update(self, client, db_session, auth_headers):
        """测试提交答案后更新等级"""
        question = Question(
            user_id=1,
            source="Hello",
            target="你好",
            direction="zh_to_en",
            difficulty="beginner",
            topic="daily",
            is_cached=False
        )
        db_session.add(question)
        await db_session.commit()
        await db_session.refresh(question)

        response = await client.post(
            "/api/questions/submit",
            headers=auth_headers,
            json={
                "submissions": [
                    {
                        "question_id": question.id,
                        "user_answer": "你好",  # 正确答案
                        "order": 0
                    }
                ]
            }
        )

        assert response.status_code == 200
        data = response.json()
        # 全部正确应该更新等级
        assert data["level"] in ["beginner", "intermediate", "advanced"]


class TestQuestionHistory:
    """答题历史测试"""

    @pytest.mark.asyncio
    async def test_get_history_success(self, client, auth_headers):
        """测试获取答题历史"""
        response = await client.get(
            "/api/questions/history",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "limit" in data

    @pytest.mark.asyncio
    async def test_get_history_pagination(self, client, auth_headers):
        """测试历史分页"""
        response = await client.get(
            "/api/questions/history",
            params={"page": 1, "limit": 5},
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 1
        assert data["limit"] == 5

    @pytest.mark.asyncio
    async def test_get_history_without_auth(self, client):
        """测试未登录获取历史"""
        response = await client.get("/api/questions/history")

        assert response.status_code == 401
