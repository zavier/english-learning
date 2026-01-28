from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float
from sqlalchemy.sql import func
from app.db.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    nickname = Column(String(100), default="")
    phone = Column(String(20), default="")
    bio = Column(String(500), default="")

    # API quota
    api_quota = Column(Integer, default=100)
    api_used = Column(Integer, default=0)

    # Learning stats
    current_level = Column(String(20), default="beginner")
    total_questions = Column(Integer, default=0)
    correct_count = Column(Integer, default=0)
    current_elo = Column(Integer, default=1200)
    streak = Column(Integer, default=0)
    last_practice_date = Column(DateTime)

    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    def get_accuracy(self):
        if self.total_questions == 0:
            return 0
        return round(self.correct_count / self.total_questions * 100, 1)
