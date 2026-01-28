"""
评测 API 集成测试
测试批量评测、评测历史等功能
"""
import pytest
import pytest_asyncio
from unittest.mock import patch, AsyncMock

from app.models.question import Question, Submission


class TestEvaluationBatch:
    """批量评测测试"""

    @pytest.mark.asyncio
    async def test_evaluate_batch_success(self, client, db_session, auth_headers):
        """测试成功批量评测"""
        # 创建测试题目
        question = Question(
            user_id=1,
            source="Hello, World!",
            target="你好，世界！",
            direction="en_to_zh",
            difficulty="intermediate",
            topic="daily",
            is_cached=False
        )
        db_session.add(question)
        await db_session.commit()
        await db_session.refresh(question)

        with patch("app.api.evaluation.ai_service.evaluate_translation", new_callable=AsyncMock) as mock_evaluate:
            mock_evaluate.return_value = {
                "accuracy": 85,
                "fluency": 90,
                "grammar": 88,
                "vocabulary": 92,
                "total_score": 88,
                "feedback": "Good translation!"
            }

            response = await client.post(
                "/api/evaluation/batch",
                headers=auth_headers,
                json={
                    "submissions": [
                        {
                            "question_id": question.id,
                            "user_answer": "你好，世界！",
                            "order": 0
                        }
                    ]
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert "total" in data
            assert "correct" in data
            assert "items" in data

    @pytest.mark.asyncio
    async def test_evaluate_batch_multiple_questions(self, client, db_session, auth_headers):
        """测试多题批量评测"""
        questions = []
        for i in range(3):
            q = Question(
                user_id=1,
                source=f"Test {i}",
                target=f"测试 {i}",
                direction="en_to_zh",
                difficulty="beginner",
                topic="daily",
                is_cached=False
            )
            db_session.add(q)
            questions.append(q)

        await db_session.commit()

        for q in questions:
            await db_session.refresh(q)

        with patch("app.api.evaluation.ai_service.evaluate_translation", new_callable=AsyncMock) as mock_evaluate:
            mock_evaluate.return_value = {
                "accuracy": 80,
                "fluency": 85,
                "grammar": 82,
                "vocabulary": 88,
                "total_score": 83,
                "feedback": "Good!"
            }

            response = await client.post(
                "/api/evaluation/batch",
                headers=auth_headers,
                json={
                    "submissions": [
                        {
                            "question_id": q.id,
                            "user_answer": f"测试 {i}",
                            "order": i
                        }
                        for i, q in enumerate(questions)
                    ]
                }
            )

            assert response.status_code == 200
            data = response.json()
            assert data["total"] == 3

    @pytest.mark.asyncio
    async def test_evaluate_batch_quota_exceeded(self, client, test_user, auth_headers):
        """测试配额用完"""
        test_user.api_quota = 0
        test_user.api_used = 0

        response = await client.post(
            "/api/evaluation/batch",
            headers=auth_headers,
            json={"submissions": []}
        )

        assert response.status_code == 403
        assert "配额" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_evaluate_batch_empty_submissions(self, client, auth_headers):
        """测试空提交列表"""
        response = await client.post(
            "/api/evaluation/batch",
            headers=auth_headers,
            json={"submissions": []}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0

    @pytest.mark.asyncio
    async def test_evaluate_batch_invalid_question(self, client, auth_headers):
        """测试无效题目 ID"""
        response = await client.post(
            "/api/evaluation/batch",
            headers=auth_headers,
            json={
                "submissions": [
                    {
                        "question_id": 99999,
                        "user_answer": "测试答案",
                        "order": 0
                    }
                ]
            }
        )

        assert response.status_code == 200  # 无效题目会被跳过


class TestEvaluationResult:
    """评测结果查询测试"""

    @pytest.mark.asyncio
    async def test_get_evaluation_result_success(self, client, db_session, auth_headers):
        """测试获取评测结果"""
        question = Question(
            user_id=1,
            source="Hello",
            target="你好",
            direction="en_to_zh",
            difficulty="beginner",
            topic="daily",
            is_cached=False
        )
        db_session.add(question)
        await db_session.commit()
        await db_session.refresh(question)

        submission = Submission(
            user_id=1,
            question_id=question.id,
            user_answer="你好",
            accuracy_score=85,
            fluency_score=90,
            grammar_score=88,
            vocabulary_score=92,
            total_score=88,
            feedback="Good!",
            reference="你好"
        )
        db_session.add(submission)
        await db_session.commit()
        await db_session.refresh(submission)

        response = await client.get(
            f"/api/evaluation/{submission.id}",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == submission.id
        assert data["total_score"] == 88

    @pytest.mark.asyncio
    async def test_get_evaluation_result_not_found(self, client, auth_headers):
        """测试评测结果不存在"""
        response = await client.get(
            "/api/evaluation/99999",
            headers=auth_headers
        )

        assert response.status_code == 404
        assert "不存在" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_get_evaluation_result_wrong_user(self, client, db_session, auth_headers):
        """测试获取他人评测结果"""
        question = Question(
            user_id=2,  # 不同用户
            source="Hello",
            target="你好",
            direction="en_to_zh",
            difficulty="beginner",
            topic="daily",
            is_cached=False
        )
        db_session.add(question)
        await db_session.commit()
        await db_session.refresh(question)

        submission = Submission(
            user_id=2,
            question_id=question.id,
            user_answer="你好",
            total_score=88,
            reference="你好"
        )
        db_session.add(submission)
        await db_session.commit()

        response = await client.get(
            f"/api/evaluation/{submission.id}",
            headers=auth_headers
        )

        assert response.status_code == 404


class TestEvaluationHistory:
    """评测历史测试"""

    @pytest.mark.asyncio
    async def test_get_evaluation_history_success(self, client, db_session, auth_headers):
        """测试获取评测历史"""
        response = await client.get(
            "/api/evaluation/history",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "limit" in data

    @pytest.mark.asyncio
    async def test_get_evaluation_history_pagination(self, client, auth_headers):
        """测试历史分页"""
        response = await client.get(
            "/api/evaluation/history",
            params={"page": 1, "limit": 5},
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 1
        assert data["limit"] == 5

    @pytest.mark.asyncio
    async def test_get_evaluation_history_with_data(self, client, db_session, auth_headers):
        """测试带数据的评测历史"""
        question = Question(
            user_id=1,
            source="Hello",
            target="你好",
            direction="en_to_zh",
            difficulty="beginner",
            topic="daily",
            is_cached=False
        )
        db_session.add(question)
        await db_session.commit()
        await db_session.refresh(question)

        submission = Submission(
            user_id=1,
            question_id=question.id,
            user_answer="你好",
            total_score=85,
            reference="你好"
        )
        db_session.add(submission)
        await db_session.commit()

        response = await client.get(
            "/api/evaluation/history",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) > 0
