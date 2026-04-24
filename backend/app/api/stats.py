from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from sqlalchemy import and_
from datetime import datetime, timedelta
from typing import List

from app.db.database import get_db
from app.auth.auth import get_current_user
from app.models.user import User
from app.models.question import Submission, Question
from app.schemas.stats import (
    StatsSummary,
    HistoryResponse,
    HistoryItem,
    WeaknessItem,
    ProgressResponse,
    ProgressItem,
    AccuracyByTopic
)

router = APIRouter()


@router.get("/summary", response_model=StatsSummary)
async def get_summary(current_user: User = Depends(get_current_user)):
    """获取学习统计概览"""
    return {
        "total_questions": current_user.total_questions,
        "total_sessions": max(1, current_user.total_questions // 10),
        "accuracy": current_user.get_accuracy(),
        "avg_score": 75,  # Can be calculated from submissions
        "current_level": current_user.current_level,
        "streak": current_user.streak,
        "elo": current_user.current_elo
    }


@router.get("/history", response_model=HistoryResponse)
async def get_history(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=50),
    start_date: str = None,
    end_date: str = None,
    topic: str = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取学习历史"""
    offset = (page - 1) * limit

    # Build query
    query = select(Submission).where(Submission.user_id == current_user.id)

    if start_date:
        query = query.where(Submission.created_at >= datetime.fromisoformat(start_date))
    if end_date:
        query = query.where(Submission.created_at <= datetime.fromisoformat(end_date))

    # Get submissions
    result = await db.execute(
        query.order_by(desc(Submission.created_at))
        .offset(offset)
        .limit(limit)
    )
    submissions = result.scalars().all()

    # Get total count
    count_query = select(func.count(Submission.id)).where(Submission.user_id == current_user.id)
    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    # Group by session (simplified - group by date)
    items = []
    current_date = None
    session_submissions = []

    for sub in submissions:
        sub_date = sub.created_at.date()
        if sub_date != current_date and session_submissions:
            # Save previous session
            session_date = session_submissions[0].created_at
            session_scores = [s.total_score for s in session_submissions]
            items.append(HistoryItem(
                id=session_submissions[0].id,
                date=session_date,
                direction="zh_to_en",
                topic="mixed",
                question_count=len(session_submissions),
                duration=15,
                accuracy=sum(session_scores) / len(session_scores),
                avg_score=sum(session_scores) / len(session_scores)
            ))
            session_submissions = []
        session_submissions.append(sub)
        current_date = sub_date

    # Save last session
    if session_submissions:
        session_date = session_submissions[0].created_at
        session_scores = [s.total_score for s in session_submissions]
        items.append(HistoryItem(
            id=session_submissions[0].id,
            date=session_date,
            direction="zh_to_en",
            topic="mixed",
            question_count=len(session_submissions),
            duration=15,
            accuracy=sum(session_scores) / len(session_scores),
            avg_score=sum(session_scores) / len(session_scores)
        ))

    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit
    }


@router.get("/weaknesses", response_model=List[WeaknessItem])
async def get_weaknesses(current_user: User = Depends(get_current_user)):
    """获取薄弱点分析"""
    # Mock data - in production, calculate from actual submissions
    return [
        {
            "topic": "商务沟通",
            "accuracy": 65,
            "tips": ["多积累商务术语", "练习正式语体表达"]
        },
        {
            "topic": "科技",
            "accuracy": 58,
            "tips": ["学习科技术语", "了解技术文档常用句式"]
        },
        {
            "topic": "时态运用",
            "accuracy": 72,
            "tips": ["注意动词时态变化", "练习复杂句式"]
        }
    ]


@router.get("/progress", response_model=ProgressResponse)
async def get_progress(
    range: str = Query("week", pattern="^(week|month|all)$"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取学习进度数据"""
    # Calculate date range
    if range == "week":
        start_date = datetime.now() - timedelta(days=7)
    elif range == "month":
        start_date = datetime.now() - timedelta(days=30)
    else:
        start_date = datetime.now() - timedelta(days=365)

    # Get submissions in range
    result = await db.execute(
        select(Submission)
        .where(
            and_(
                Submission.user_id == current_user.id,
                Submission.created_at >= start_date
            )
        )
        .order_by(Submission.created_at)
    )
    submissions = result.scalars().all()

    # Group by date
    daily_data = {}
    for sub in submissions:
        date_key = sub.created_at.strftime("%Y-%m-%d")
        if date_key not in daily_data:
            daily_data[date_key] = []
        daily_data[date_key].append(sub.total_score)

    # Build response
    items = []
    for date, scores in sorted(daily_data.items()):
        items.append(ProgressItem(
            date=date,
            accuracy=sum(scores) / len(scores),
            avg_score=int(sum(scores) / len(scores)),
            question_count=len(scores)
        ))

    return {"items": items}


@router.get("/accuracy-by-topic", response_model=List[AccuracyByTopic])
async def get_accuracy_by_topic(current_user: User = Depends(get_current_user)):
    """获取各主题正确率"""
    # Mock data - in production, calculate from actual data
    return [
        {"topic": "日常对话", "accuracy": 85, "total": 50},
        {"topic": "商务沟通", "accuracy": 72, "total": 30},
        {"topic": "科技", "accuracy": 68, "total": 25},
        {"topic": "旅游", "accuracy": 90, "total": 20}
    ]
