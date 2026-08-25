from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime

class Classroom(Base):
    __tablename__ = "classrooms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    block = Column(String(50), default="Block A")
    floor = Column(Integer, default=1)
    capacity = Column(Integer, default=60)
    current_occupancy = Column(Integer, default=0)
    room_type = Column(String(50), default="classroom")  # classroom, seminar_hall, faculty_room
    status = Column(String(50), default="NORMAL")  # NORMAL, ATTENTION, CRITICAL
    has_projector = Column(Boolean, default=True)
    has_ac = Column(Boolean, default=True)
    has_wifi = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Lab(Base):
    __tablename__ = "labs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    block = Column(String(50), default="Block A")
    floor = Column(Integer, default=1)
    capacity = Column(Integer, default=60)
    current_occupancy = Column(Integer, default=0)
    lab_type = Column(String(50), default="computer")  # computer, research, project
    utilization_percent = Column(Float, default=0.0)
    status = Column(String(50), default="NORMAL")  # NORMAL, ATTENTION, CRITICAL
    last_maintenance = Column(DateTime)
    next_maintenance = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    equipment = relationship("Equipment", back_populates="lab", cascade="all, delete-orphan")

class Equipment(Base):
    __tablename__ = "equipment"

    id = Column(Integer, primary_key=True, index=True)
    lab_id = Column(Integer, ForeignKey("labs.id"), nullable=False)
    name = Column(String(100), nullable=False)
    equipment_type = Column(String(50), default="computer")
    total_quantity = Column(Integer, default=0)
    working = Column(Integer, default=0)
    faulty = Column(Integer, default=0)
    under_maintenance = Column(Integer, default=0)
    status = Column(String(50), default="NORMAL")
    last_maintenance = Column(DateTime)
    next_maintenance = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    lab = relationship("Lab", back_populates="equipment")

class Maintenance(Base):
    __tablename__ = "maintenance"

    id = Column(Integer, primary_key=True, index=True)
    entity_type = Column(String(50))  # lab, equipment, classroom
    entity_id = Column(Integer)
    title = Column(String(255))
    description = Column(Text)
    status = Column(String(50), default="pending")  # pending, in_progress, completed
    priority = Column(String(50), default="medium")  # low, medium, high, critical
    scheduled_date = Column(DateTime)
    completed_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
