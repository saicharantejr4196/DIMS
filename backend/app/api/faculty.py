from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.auth import get_current_user
from app.models.user import User
from app.models.faculty import Faculty
from app.models.course import CourseAssignment, Course

router = APIRouter(prefix="/faculty", tags=["Faculty"])

@router.get("")
def get_all_faculty(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    faculties = db.query(Faculty).all()
    result = []
    for f in faculties:
        # Calculate workload index: based on classes per week (max ~18)
        workload_pct = min(round((f.classes_per_week / 18) * 100, 1), 100)
        status = "HIGH" if workload_pct >= 85 else "NORMAL" if workload_pct >= 50 else "LOW"
        
        # Get assigned courses
        assignments = db.query(CourseAssignment).filter(CourseAssignment.faculty_id == f.id).all()
        courses = [ca.course.name for ca in assignments if ca.course]
        
        result.append({
            "id": f.id,
            "user_id": f.user_id,
            "name": f.user.full_name,
            "email": f.user.email,
            "employee_id": f.employee_id,
            "department": f.department,
            "designation": f.designation,
            "specialization": f.specialization,
            "experience_years": f.experience_years,
            "classes_per_week": f.classes_per_week,
            "workload_index": workload_pct,
            "workload_status": status,
            "courses": courses,
            "courses_count": len(courses),
            "pending_tasks": 2 if workload_pct > 80 else 0
        })
    return result

@router.get("/{faculty_id}")
def get_faculty_detail(faculty_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    f = db.query(Faculty).filter(Faculty.id == faculty_id).first()
    if not f:
        raise HTTPException(status_code=404, detail="Faculty not found")
    
    workload_pct = min(round((f.classes_per_week / 18) * 100, 1), 100)
    assignments = db.query(CourseAssignment).filter(CourseAssignment.faculty_id == f.id).all()
    courses_detail = [{
        "code": ca.course.code,
        "name": ca.course.name,
        "credits": ca.course.credits,
        "section": ca.section,
        "type": ca.course.course_type
    } for ca in assignments if ca.course]

    return {
        "id": f.id,
        "user_id": f.user_id,
        "name": f.user.full_name,
        "email": f.user.email,
        "employee_id": f.employee_id,
        "department": f.department,
        "designation": f.designation,
        "specialization": f.specialization,
        "experience_years": f.experience_years,
        "classes_per_week": f.classes_per_week,
        "workload_index": workload_pct,
        "workload_status": "HIGH" if workload_pct >= 85 else "NORMAL",
        "courses": courses_detail,
        "research_interests": f.research_interests
    }
