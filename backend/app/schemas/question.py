from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


# Question schemas
class QuestionResponse(BaseModel):
    id: int
    source: str
    target: str
    direction: str
    difficulty: str
    topic: str
    is_level_test: bool = False

    class Config:
        from_attributes = True


class QuestionGenerateRequest(BaseModel):
    direction: str = Field(..., description="zh_to_en | en_to_zh")
    topic: str
    difficulty: str
    quantity: int = Field(default=10, ge=5, le=20)


class QuestionGenerateResponse(BaseModel):
    questions: List[QuestionResponse]


class LevelTestResponse(BaseModel):
    questions: List[QuestionResponse]


class TopicResponse(BaseModel):
    value: str
    label: str


class SubmissionCreate(BaseModel):
    question_id: int
    user_answer: str
    order: int = 1


class SubmissionBatchCreate(BaseModel):
    type: str = "practice"  # practice | level_test
    direction: str
    submissions: List[SubmissionCreate]


class SubmissionResponse(BaseModel):
    id: int
    question_id: int
    user_answer: str
    order: int
    total_score: float
    feedback: str
    reference: str
    created_at: datetime

    class Config:
        from_attributes = True


class EvaluationResult(BaseModel):
    question_id: int
    order: int
    source: str
    user_answer: str
    reference: str
    score: float
    breakdown: dict
    feedback: str


class EvaluationResponse(BaseModel):
    total: int
    correct: int
    average_score: float
    items: List[EvaluationResult]
