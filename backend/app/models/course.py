from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime

class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    department = Column(String(100), default="CSE (AI & ML)")
    semester = Column(Integer)
    year = Column(Integer)
    credits = Column(Integer, default=3)
    course_type = Column(String(50), default="Theory")  # Theory, Lab, Elective
    created_at = Column(DateTime, default=datetime.utcnow)

    assignments_rel = relationship("CourseAssignment", back_populates="course")
    enrollments = relationship("Enrollment", back_populates="course")

class CourseAssignment(Base):
    __tablename__ = "course_assignments"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    faculty_id = Column(Integer, ForeignKey("faculty.id"), nullable=False)
    academic_year = Column(String(20), default="2026-27")
    section = Column(String(10))

    course = relationship("Course", back_populates="assignments_rel")
    faculty = relationship("Faculty", back_populates="course_assignments")

class Enrollment(Base):
    __tablename__ = "enrollments"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    academic_year = Column(String(20), default="2026-27")
    grade = Column(String(5))

    student = relationship("Student", back_populates="enrollments")
    course = relationship("Course", back_populates="enrollments")

class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"))
    date = Column(DateTime, nullable=False)
    status = Column(String(20), default="present")  # present, absent, late
    created_at = Column(DateTime, default=datetime.utcnow)

    student = relationship("Student", back_populates="attendance_records")

class Mark(Base):
    __tablename__ = "marks"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"))
    exam_type = Column(String(50))  # Internal-1, Internal-2, Mid, Assignment
    max_marks = Column(Float, default=100)
    obtained_marks = Column(Float, default=0)
    date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

    student = relationship("Student", back_populates="marks")

class Assignment(Base):
    __tablename__ = "assignments"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"))
    title = Column(String(255))
    status = Column(String(50), default="pending")  # pending, submitted, late, missing
    due_date = Column(DateTime)
    submitted_date = Column(DateTime)
    score = Column(Float)
    max_score = Column(Float, default=100)
    created_at = Column(DateTime, default=datetime.utcnow)

    student = relationship("Student", back_populates="assignments")

class Placement(Base):
    __tablename__ = "placements"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), unique=True, nullable=False)
    company = Column(String(255))
    role = Column(String(255))
    package_lpa = Column(Float)
    placement_date = Column(DateTime)
    status = Column(String(50), default="placed")  # placed, offer, rejected, pending

    student = relationship("Student", back_populates="placement")

class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    event_type = Column(String(50))  # exam, event, meeting, deadline
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    location = Column(String(255))
    department = Column(String(100), default="CSE (AI & ML)")
    created_at = Column(DateTime, default=datetime.utcnow)
