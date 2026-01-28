from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class StatsSummary(BaseModel):
    total_questions: int
    total_sessions: int
    accuracy: float
    avg_score: float
    current_level: str
    streak: int
    elo: int


class HistoryItem(BaseModel):
    id: int
    date: datetime
    direction: str
    topic: str
    question_count: int
    duration: int
    accuracy: float
    avg_score: float


class HistoryResponse(BaseModel):
    items: List[HistoryItem]
    total: int
    page: int
    limit: int


class WeaknessItem(BaseModel):
    topic: str
    accuracy: float
    tips: List[str]


class ProgressItem(BaseModel):
    date: str
    accuracy: float
    avg_score: int
    question_count: int


class ProgressResponse(BaseModel):
    items: List[ProgressItem]


class AccuracyByTopic(BaseModel):
    topic: str
    accuracy: float
    total: int
