from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from app.database import get_db
from app.auth.auth import get_current_user
from app.models.user import User
from app.models.student import Student
from app.models.course import Attendance, Mark, Assignment
from app.services.analytics import calculate_student_risk

router = APIRouter(prefix="/students", tags=["Students"])

@router.get("")
def get_students(
    year: Optional[int] = None,
    section: Optional[str] = None,
    risk_level: Optional[str] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Student)
    if year:
        query = query.filter(Student.year == year)
    if section:
        query = query.filter(Student.section == section)
    if search:
        query = query.join(User).filter(
            (User.full_name.ilike(f"%{search}%")) | (Student.roll_number.ilike(f"%{search}%"))
        )

    total = query.count()
    students = query.offset((page - 1) * limit).limit(limit).all()

    result = []
    for s in students:
        # Calculate attendance
        total_att = db.query(Attendance).filter(Attendance.student_id == s.id).count()
        present = db.query(Attendance).filter(Attendance.student_id == s.id, Attendance.status == "present").count()
        att_pct = round((present / max(total_att, 1)) * 100, 1)

        # Calculate internal marks avg
        marks = db.query(Mark).filter(Mark.student_id == s.id).all()
        avg_marks = round(sum(m.obtained_marks for m in marks) / max(len(marks), 1), 1) if marks else 0

        # Risk
        risk = calculate_student_risk(s, db)

        student_data = {
            "id": s.id,
            "user_id": s.user_id,
            "name": s.user.full_name,
            "roll_number": s.roll_number,
            "year": s.year,
            "section": s.section,
            "department": s.department,
            "cgpa": s.cgpa,
            "attendance": att_pct,
            "internal_marks": avg_marks,
            "risk_score": risk["risk_score"],
            "risk_level": risk["risk_level"],
        }
        result.append(student_data)

    # Filter by risk level after calculation
    if risk_level:
        result = [s for s in result if s["risk_level"] == risk_level.upper()]

    # Risk distribution
    high_risk = sum(1 for s in result if s["risk_level"] == "HIGH")
    med_risk = sum(1 for s in result if s["risk_level"] == "MEDIUM")
    low_risk = sum(1 for s in result if s["risk_level"] == "LOW")

    return {
        "students": result,
        "total": total,
        "page": page,
        "limit": limit,
        "risk_distribution": {"high": high_risk, "medium": med_risk, "low": low_risk},
    }

@router.get("/{student_id}")
def get_student(student_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    risk = calculate_student_risk(student, db)

    # Get marks by subject
    marks = db.query(Mark).filter(Mark.student_id == student.id).all()
    marks_by_exam = {}
    for m in marks:
        if m.exam_type not in marks_by_exam:
            marks_by_exam[m.exam_type] = []
        marks_by_exam[m.exam_type].append({
            "course_id": m.course_id,
            "obtained": m.obtained_marks,
            "max": m.max_marks,
        })

    # Assignments
    assignments = db.query(Assignment).filter(Assignment.student_id == student.id).all()

    return {
        "id": student.id,
        "user_id": student.user_id,
        "name": student.user.full_name,
        "email": student.user.email,
        "roll_number": student.roll_number,
        "department": student.department,
        "year": student.year,
        "section": student.section,
        "semester": student.semester,
        "cgpa": student.cgpa,
        "admission_year": student.admission_year,
        "risk": risk,
        "marks_by_exam": marks_by_exam,
        "assignments": [{"id": a.id, "title": a.title, "status": a.status,
                         "score": a.score, "max_score": a.max_score} for a in assignments],
    }

@router.get("/{student_id}/risk")
def get_student_risk(student_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return calculate_student_risk(student, db)
