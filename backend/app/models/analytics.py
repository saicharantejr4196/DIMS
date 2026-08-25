from sqlalchemy import Column, Integer, String, DateTime, Float, Text, Boolean
from app.database import Base
from datetime import datetime

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    alert_type = Column(String(50), nullable=False)  # academic, infrastructure, attendance, general
    severity = Column(String(50), nullable=False)  # CRITICAL, WARNING, INFO, SUCCESS
    title = Column(String(255), nullable=False)
    description = Column(Text)
    related_entity_type = Column(String(50))  # student, lab, course
    related_entity_id = Column(Integer)
    status = Column(String(50), default="unread")  # unread, read, resolved
    created_at = Column(DateTime, default=datetime.utcnow)

class AIPrediction(Base):
    __tablename__ = "ai_predictions"

    id = Column(Integer, primary_key=True, index=True)
    prediction_type = Column(String(50))  # student_risk, attendance_trend, maintenance, workload
    entity_type = Column(String(50))
    entity_id = Column(Integer)
    title = Column(String(255))
    description = Column(Text)
    prediction_value = Column(Float)
    confidence = Column(Float, default=0.8)
    severity = Column(String(50), default="INFO")
    evidence = Column(Text)
    recommendation = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

class AIRecommendation(Base):
    __tablename__ = "ai_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    recommendation_type = Column(String(50))
    title = Column(String(255))
    description = Column(Text)
    priority = Column(String(50), default="medium")
    target_role = Column(String(50))
    related_entity_type = Column(String(50))
    related_entity_id = Column(Integer)
    status = Column(String(50), default="active")
    created_at = Column(DateTime, default=datetime.utcnow)

class AIInsight(Base):
    __tablename__ = "ai_insights"

    id = Column(Integer, primary_key=True, index=True)
    insight_type = Column(String(50))  # risk, performance, attendance, infrastructure, engagement
    severity = Column(String(50), default="INFO")  # CRITICAL, WARNING, INFO, SUCCESS
    title = Column(String(255))
    description = Column(Text)
    evidence = Column(Text)
    prediction = Column(Text)
    recommendation = Column(Text)
    related_entity_type = Column(String(50))
    related_entity_id = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    role = Column(String(20), default="user")  # user, assistant
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
