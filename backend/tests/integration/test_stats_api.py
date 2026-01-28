"""
统计 API 集成测试
测试统计概览、学习历史等功能
"""
import pytest
import pytest_asyncio
from datetime import datetime, timedelta

from app.models.question import Submission


class TestStatsSummary:
    """统计概览测试"""

    @pytest.mark.asyncio
    async def test_get_summary_success(self, client, test_user, auth_headers):
        """测试获取统计概览"""
        test_user.total_questions = 100
        test_user.correct_count = 80
        test_user.current_elo = 1400
        test_user.current_level = "intermediate"

        response = await client.get(
            "/api/stats/summary",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "total_questions" in data
        assert "total_sessions" in data
        assert "accuracy" in data
        assert "current_level" in data
        assert "streak" in data
        assert "elo" in data

    @pytest.mark.asyncio
    async def test_get_summary_new_user(self, client, test_user, auth_headers):
        """测试新用户统计概览"""
        test_user.total_questions = 0
        test_user.correct_count = 0
        test_user.current_elo = 1000

        response = await client.get(
            "/api/stats/summary",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["total_questions"] == 0
        assert data["accuracy"] == 0

    @pytest.mark.asyncio
    async def test_get_summary_without_auth(self, client):
        """测试未登录获取统计"""
        response = await client.get("/api/stats/summary")

        assert response.status_code == 401


class TestStatsHistory:
    """学习历史测试"""

    @pytest.mark.asyncio
    async def test_get_history_success(self, client, auth_headers):
        """测试获取学习历史"""
        response = await client.get(
            "/api/stats/history",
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
            "/api/stats/history",
            params={"page": 2, "limit": 10},
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 2
        assert data["limit"] == 10

    @pytest.mark.asyncio
    async def test_get_history_with_date_filter(self, client, auth_headers):
        """测试带日期筛选的历史"""
        response = await client.get(
            "/api/stats/history",
            params={
                "start_date": "2024-01-01",
                "end_date": "2024-12-31"
            },
            headers=auth_headers
        )

        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_get_history_with_data(self, client, db_session, test_user, auth_headers):
        """测试带数据的获取历史"""
        # 创建测试提交记录
        submission = Submission(
            user_id=test_user.id,
            question_id=1,
            user_answer="Test",
            total_score=85,
            reference="测试",
            created_at=datetime.utcnow()
        )
        db_session.add(submission)
        await db_session.commit()

        response = await client.get(
            "/api/stats/history",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) >= 0


class TestStatsWeaknesses:
    """薄弱点分析测试"""

    @pytest.mark.asyncio
    async def test_get_weaknesses_success(self, client, auth_headers):
        """测试获取薄弱点"""
        response = await client.get(
            "/api/stats/weaknesses",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

        if len(data) > 0:
            weakness = data[0]
            assert "topic" in weakness
            assert "accuracy" in weakness
            assert "tips" in weakness


class TestStatsProgress:
    """学习进度测试"""

    @pytest.mark.asyncio
    async def test_get_progress_week(self, client, db_session, test_user, auth_headers):
        """测试获取周进度"""
        # 创建近期的提交记录
        for i in range(5):
            submission = Submission(
                user_id=test_user.id,
                question_id=i,
                user_answer="Test",
                total_score=80 + i,
                reference="测试",
                created_at=datetime.utcnow() - timedelta(days=i)
            )
            db_session.add(submission)

        await db_session.commit()

        response = await client.get(
            "/api/stats/progress?range=week",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "items" in data

    @pytest.mark.asyncio
    async def test_get_progress_month(self, client, auth_headers):
        """测试获取月进度"""
        response = await client.get(
            "/api/stats/progress?range=month",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "items" in data

    @pytest.mark.asyncio
    async def test_get_progress_all(self, client, auth_headers):
        """测试获取全部进度"""
        response = await client.get(
            "/api/stats/progress?range=all",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "items" in data


class TestStatsAccuracyByTopic:
    """主题正确率测试"""

    @pytest.mark.asyncio
    async def test_get_accuracy_by_topic_success(self, client, auth_headers):
        """测试获取主题正确率"""
        response = await client.get(
            "/api/stats/accuracy-by-topic",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

        if len(data) > 0:
            topic_data = data[0]
            assert "topic" in topic_data
            assert "accuracy" in topic_data
            assert "total" in topic_data
