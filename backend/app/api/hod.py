from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from app.database import get_db
from app.auth.auth import require_hod, get_current_user
from app.models.user import User, UserProfile, ProfileLink, Skill, Certificate, ProfileProject
from app.models.student import Student
from app.services.ai_service import handle_professional_lookup

router = APIRouter(prefix="/hod", tags=["HOD Intelligence"])

class HODQueryRequest(BaseModel):
    query: str

@router.get("/students/search")
def search_students_hod(
    q: str = Query(..., min_length=1),
    hod_user: User = Depends(require_hod),
    db: Session = Depends(get_db)
):
    """HOD-only student lookup for cross-student professional discovery."""
    students = db.query(Student).join(User).filter(
        (User.full_name.ilike(f"%{q}%")) | (Student.roll_number.ilike(f"%{q}%"))
    ).limit(20).all()

    return [{
        "id": s.id,
        "roll_number": s.roll_number,
        "name": s.user.full_name,
        "email": s.user.email,
        "year": s.year,
        "section": s.section,
        "cgpa": s.cgpa
    } for s in students]

@router.get("/students/{student_id}/professional-profile")
def get_student_professional_profile_hod(
    student_id: int,
    hod_user: User = Depends(require_hod),
    db: Session = Depends(get_db)
):
    """HOD-only access to view a student's full professional profile (LinkedIn, GitHub, certs, projects)."""
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    user = student.user
    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()

    links = db.query(ProfileLink).filter(ProfileLink.profile_id == profile.id).all() if profile else []
    skills = db.query(Skill).filter(Skill.profile_id == profile.id).all() if profile else []
    certs = db.query(Certificate).filter(Certificate.profile_id == profile.id).all() if profile else []
    projects = db.query(ProfileProject).filter(ProfileProject.profile_id == profile.id).all() if profile else []

    return {
        "student": {
            "id": student.id,
            "roll_number": student.roll_number,
            "name": user.full_name,
            "email": user.email,
            "year": student.year,
            "section": student.section,
            "cgpa": student.cgpa
        },
        "profile": {
            "bio": profile.bio if profile else None,
            "career_interests": profile.career_interests if profile else None,
            "skills": [s.skill_name for s in skills],
            "links": [{l.platform: l.url} for l in links],
            "certificates": [{
                "id": c.id,
                "title": c.title,
                "issuer": c.issuer,
                "issue_date": str(c.issue_date.date()) if c.issue_date else None,
                "credential_id": c.credential_id,
                "credential_url": c.credential_url,
                "status": c.verification_status
            } for c in certs],
            "projects": [{
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "technologies": p.technologies,
                "github_url": p.github_url,
                "demo_url": p.demo_url
            } for p in projects]
        }
    }

@router.post("/ai/query")
def hod_ai_query(
    req: HODQueryRequest,
    hod_user: User = Depends(require_hod),
    db: Session = Depends(get_db)
):
    """HOD-only direct TwinAI intelligence query endpoint for cross-student professional queries."""
    result = handle_professional_lookup(req.query, db)
    return {"query": req.query, "response": result}
