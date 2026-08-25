from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime

class Faculty(Base):
    __tablename__ = "faculty"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    employee_id = Column(String(20), unique=True, index=True, nullable=False)
    department = Column(String(100), default="CSE (AI & ML)")
    designation = Column(String(100), nullable=False)
    specialization = Column(String(255))
    experience_years = Column(Integer, default=0)
    classes_per_week = Column(Integer, default=0)
    research_interests = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="faculty")
    course_assignments = relationship("CourseAssignment", back_populates="faculty", cascade="all, delete-orphan")
