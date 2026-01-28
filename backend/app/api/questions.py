from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List

from app.db.database import get_db
from app.auth.auth import get_current_user
from app.models.user import User
from app.models.question import Question, Submission
from app.schemas.question import (
    QuestionGenerateRequest,
    QuestionGenerateResponse,
    LevelTestResponse,
    TopicResponse,
    SubmissionBatchCreate,
    EvaluationResponse,
    SubmissionResponse
)
from app.services.ai_service import ai_service
from app.services.difficulty_service import difficulty_service

router = APIRouter()

# 主题列表
TOPICS = [
    {"value": "daily", "label": "日常对话"},
    {"value": "business", "label": "商务沟通"},
    {"value": "technology", "label": "科技"},
    {"value": "travel", "label": "旅游"},
    {"value": "academic", "label": "学术"},
    {"value": "literature", "label": "文学"}
]


@router.get("/topics", response_model=List[TopicResponse])
async def get_topics():
    """获取主题列表"""
    return TOPICS


@router.get("/generate", response_model=QuestionGenerateResponse)
async def generate_questions(
    params: QuestionGenerateRequest = Depends(),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """生成翻译练习题目"""
    # Check API quota
    if current_user.api_used >= current_user.api_quota:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="API配额已用完，请升级或等待重置"
        )

    # Generate questions via AI
    questions_data = await ai_service.generate_questions(
        direction=params.direction,
        topic=params.topic,
        difficulty=params.difficulty,
        quantity=params.quantity
    )

    if not questions_data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="题目生成失败"
        )

    # Save questions to database
    questions = []
    for q_data in questions_data:
        question = Question(
            user_id=current_user.id,
            source=q_data["source"],
            target=q_data["target"],
            direction=params.direction,
            difficulty=params.difficulty,
            topic=params.topic,
            is_cached=False
        )
        db.add(question)
        questions.append(question)

    await db.commit()

    for q in questions:
        await db.refresh(q)

    # Update API usage
    current_user.api_used += 1
    await db.commit()

    return {"questions": questions}


@router.get("/level-test", response_model=LevelTestResponse)
async def get_level_test_questions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取定级测试题目"""
    # Generate mixed difficulty questions
    difficulty_distribution = difficulty_service.generate_level_test_questions(15)

    all_questions = []
    current_direction = "zh_to_en"

    for difficulty in difficulty_distribution:
        # Toggle direction each time
        current_direction = "en_to_zh" if current_direction == "zh_to_en" else "zh_to_en"

        # Generate question for this difficulty
        questions_data = await ai_service.generate_questions(
            direction=current_direction,
            topic="mixed",
            difficulty=difficulty,
            quantity=1
        )

        if questions_data:
            q_data = questions_data[0]
            question = Question(
                user_id=current_user.id,
                source=q_data["source"],
                target=q_data["target"],
                direction=current_direction,
                difficulty=difficulty,
                topic="level_test",
                is_level_test=True
            )
            db.add(question)
            all_questions.append(question)

    await db.commit()

    for q in all_questions:
        await db.refresh(q)

    return {"questions": all_questions}


@router.post("/submit", response_model=dict)
async def submit_answers(
    data: SubmissionBatchCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """提交答题结果（用于定级测试）"""
    results = []
    total_score = 0

    for submission in data.submissions:
        # Get question
        result = await db.execute(
            select(Question).where(Question.id == submission.question_id)
        )
        question = result.scalar_one_or_none()

        if not question:
            continue

        # Simple scoring for level test
        is_correct = submission.user_answer.strip().lower() == question.target.lower()
        score = 100 if is_correct else 0

        # Save submission
        sub = Submission(
            user_id=current_user.id,
            question_id=submission.question_id,
            user_answer=submission.user_answer,
            total_score=score,
            reference=question.target
        )
        db.add(sub)

        results.append({
            "question_id": submission.question_id,
            "order": submission.order,
            "score": score,
            "is_correct": is_correct
        })

        total_score += score

    await db.commit()

    # Calculate level
    correct_count = sum(1 for r in results if r["is_correct"])
    accuracy = correct_count / len(results) if results else 0

    # Update user level based on performance
    if accuracy >= 0.8:
        current_user.current_level = "advanced"
        current_user.current_elo = 1800
    elif accuracy >= 0.6:
        current_user.current_level = "intermediate"
        current_user.current_elo = 1300
    else:
        current_user.current_level = "beginner"
        current_user.current_elo = 1000

    current_user.total_questions += len(results)
    current_user.correct_count += correct_count
    await db.commit()

    return {
        "total": len(results),
        "correct": correct_count,
        "accuracy": round(accuracy * 100, 1),
        "level": current_user.current_level,
        "elo": current_user.current_elo
    }


@router.get("/history")
async def get_question_history(
    page: int = 1,
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取答题历史"""
    offset = (page - 1) * limit

    # Get submissions grouped by session (simplified)
    result = await db.execute(
        select(Submission)
        .where(Submission.user_id == current_user.id)
        .order_by(Submission.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    submissions = result.scalars().all()

    # Get total count
    count_result = await db.execute(
        select(func.count(Submission.id))
        .where(Submission.user_id == current_user.id)
    )
    total = count_result.scalar() or 0

    return {
        "items": submissions,
        "total": total,
        "page": page,
        "limit": limit
    }
