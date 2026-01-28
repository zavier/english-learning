from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float, ForeignKey, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    source = Column(Text, nullable=False)
    target = Column(Text, nullable=False)

    direction = Column(String(20), nullable=False)  # zh_to_en | en_to_zh
    difficulty = Column(String(20), nullable=False)  # beginner | intermediate | advanced
    topic = Column(String(50), nullable=False)

    # Cache info
    is_cached = Column(Boolean, default=False)
    use_count = Column(Integer, default=0)
    max_use_count = Column(Integer, default=5)

    # For level test
    is_level_test = Column(Boolean, default=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True))

    # Relationship
    submissions = relationship("Submission", back_populates="question")


class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)

    user_answer = Column(Text, nullable=False)

    # AI evaluation
    accuracy_score = Column(Float, default=0)
    fluency_score = Column(Float, default=0)
    grammar_score = Column(Float, default=0)
    vocabulary_score = Column(Float, default=0)
    total_score = Column(Float, default=0)

    feedback = Column(Text)
    reference = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User")
    question = relationship("Question", back_populates="submissions")


class UserProficiency(Base):
    __tablename__ = "user_proficiency"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)

    proficiency_score = Column(Float, default=1200)  # ELO score
    total_questions = Column(Integer, default=0)
    correct_count = Column(Integer, default=0)

    # Topic-specific proficiency
    topic_proficiency = Column(Text)  # JSON string

    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
