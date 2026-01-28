from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.db.database import get_db
from app.auth.auth import get_current_user
from app.models.user import User
from app.models.question import Question, Submission
from app.schemas.question import (
    SubmissionBatchCreate,
    EvaluationResponse,
    EvaluationResult
)
from app.services.ai_service import ai_service

router = APIRouter()


@router.post("/batch", response_model=EvaluationResponse)
async def evaluate_batch(
    data: SubmissionBatchCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """批量评测翻译结果"""
    # Check API quota
    if current_user.api_used >= current_user.api_quota:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="API配额已用尽"
        )

    results = []
    total_score = 0
    correct_count = 0

    for submission in data.submissions:
        # Get question
        result = await db.execute(
            select(Question).where(Question.id == submission.question_id)
        )
        question = result.scalar_one_or_none()

        if not question:
            continue

        # AI evaluation
        evaluation = await ai_service.evaluate_translation(
            source=question.source,
            reference=question.target,
            user_translation=submission.user_answer
        )

        total = evaluation.get("total_score", 0)
        total_score += total

        is_correct = total >= 60
        if is_correct:
            correct_count += 1

        # Save submission
        sub = Submission(
            user_id=current_user.id,
            question_id=submission.question_id,
            user_answer=submission.user_answer,
            accuracy_score=evaluation.get("accuracy", 0),
            fluency_score=evaluation.get("fluency", 0),
            grammar_score=evaluation.get("grammar", 0),
            vocabulary_score=evaluation.get("vocabulary", 0),
            total_score=total,
            feedback=evaluation.get("feedback", ""),
            reference=question.target
        )
        db.add(sub)

        results.append(EvaluationResult(
            question_id=submission.question_id,
            order=submission.order,
            source=question.source,
            user_answer=submission.user_answer,
            reference=question.target,
            score=total,
            breakdown={
                "accuracy": evaluation.get("accuracy", 0),
                "fluency": evaluation.get("fluency", 0),
                "grammar": evaluation.get("grammar", 0),
                "vocabulary": evaluation.get("vocabulary", 0)
            },
            feedback=evaluation.get("feedback", "")
        ))

    await db.commit()

    # Update user stats
    current_user.api_used += len(results)
    current_user.total_questions += len(results)
    current_user.correct_count += correct_count

    # Update ELO
    avg_score = total_score / len(results) if results else 0
    from app.services.difficulty_service import difficulty_service

    for submission, result in zip(data.submissions, results):
        result_obj = await db.execute(
            select(Question).where(Question.id == submission.question_id)
        )
        question = result_obj.scalar_one_or_none()

        if question:
            new_elo = difficulty_service.calculate_new_elo(
                current_user.current_elo,
                question.difficulty,
                result.score / 100,
                result.score >= 60
            )
            current_user.current_elo = new_elo

    # Update level
    current_user.current_level = difficulty_service.get_level_from_elo(current_user.current_elo)
    await db.commit()

    return {
        "total": len(results),
        "correct": correct_count,
        "average_score": round(total_score / len(results), 1) if results else 0,
        "items": results
    }


@router.get("/{evaluation_id}")
async def get_evaluation_result(
    evaluation_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取单次评测结果"""
    result = await db.execute(
        select(Submission).where(
            Submission.id == evaluation_id,
            Submission.user_id == current_user.id
        )
    )
    submission = result.scalar_one_or_none()

    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="评测结果不存在"
        )

    return {
        "id": submission.id,
        "question_id": submission.question_id,
        "user_answer": submission.user_answer,
        "total_score": submission.total_score,
        "breakdown": {
            "accuracy": submission.accuracy_score,
            "fluency": submission.fluency_score,
            "grammar": submission.grammar_score,
            "vocabulary": submission.vocabulary_score
        },
        "feedback": submission.feedback,
        "reference": submission.reference,
        "created_at": submission.created_at
    }


@router.get("/history")
async def get_evaluation_history(
    page: int = 1,
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取评测历史"""
    from sqlalchemy import func

    offset = (page - 1) * limit

    result = await db.execute(
        select(Submission)
        .where(Submission.user_id == current_user.id)
        .order_by(Submission.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    submissions = result.scalars().all()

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
