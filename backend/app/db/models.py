from datetime import datetime

from sqlalchemy import Column, String, Float, Integer, Text, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship

from app.db.database import Base


class ConversationDB(Base):
    __tablename__ = "conversations"

    id = Column(String, primary_key=True)
    title = Column(String, default="")
    persona = Column(String, default="buffett")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    messages = relationship("MessageDB", back_populates="conversation", cascade="all, delete-orphan")


class MessageDB(Base):
    __tablename__ = "messages"

    id = Column(String, primary_key=True)
    conversation_id = Column(String, ForeignKey("conversations.id"), nullable=False)
    role = Column(String, nullable=False)  # "user" or "assistant"
    content = Column(Text, nullable=False)
    persona = Column(String, nullable=True)
    references = Column(JSON, default=list)
    timestamp = Column(DateTime, default=datetime.utcnow)

    conversation = relationship("ConversationDB", back_populates="messages")


class AnalysisReportDB(Base):
    __tablename__ = "analysis_reports"

    id = Column(String, primary_key=True)
    ticker = Column(String, nullable=False, index=True)
    company_name = Column(String, nullable=False)
    overall_score = Column(Float)
    report_data = Column(JSON, nullable=False)  # full report as JSON
    created_at = Column(DateTime, default=datetime.utcnow)
