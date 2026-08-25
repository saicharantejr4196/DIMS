from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.database import get_db
from app.auth.auth import get_current_user
from app.models.user import User
from app.models.student import Student
from app.models.faculty import Faculty
from app.models.course import Attendance, Mark, Placement, Event
from app.models.infrastructure import Lab, Equipment, Classroom
from app.models.analytics import Alert, AIInsight, AIRecommendation
from app.services.analytics import calculate_health_score

router = APIRouter(prefix="/reports", tags=["Reports"])

class ReportRequest(BaseModel):
    report_type: str = "monthly"  # daily, monthly, accreditation, custom
    academic_year: str = "2026–27"

@router.post("/generate")
def generate_report(
    req: ReportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    health = calculate_health_score(db)
    total_students = db.query(Student).count()
    total_faculty = db.query(Faculty).count()
    total_classrooms = db.query(Classroom).count()
    total_labs = db.query(Lab).count()

    total_att = db.query(Attendance).count()
    present_att = db.query(Attendance).filter(Attendance.status == "present").count()
    avg_att = round((present_att / max(total_att, 1)) * 100, 1)

    avg_cgpa = round(db.query(func.avg(Student.cgpa)).scalar() or 0, 2)
    placed_count = db.query(Placement).filter(Placement.status == "placed").count()
    
    critical_alerts = db.query(Alert).filter(Alert.severity == "CRITICAL").all()
    insights = db.query(AIInsight).limit(5).all()
    recommendations = db.query(AIRecommendation).filter(AIRecommendation.status == "active").all()
    events = db.query(Event).limit(5).all()
    
    equip_faulty = db.query(func.sum(Equipment.faulty)).scalar() or 0
    equip_total = db.query(func.sum(Equipment.total_quantity)).scalar() or 0

    return {
        "title": f"CSE (AI & ML) Department {req.report_type.capitalize()} Digital Twin Report",
        "institution": "Vaagdevi College of Engineering",
        "department": "Department of Computer Science and Engineering (AI & ML)",
        "academic_year": req.academic_year,
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "generated_by": current_user.full_name,
        "user_role": current_user.role,
        "health_summary": {
            "overall_score": health["overall"],
            "trend": f"+{health['trend']}%",
            "components": health["components"],
            "weights": health["weights"]
        },
        "academic_metrics": {
            "total_students": total_students,
            "average_cgpa": avg_cgpa,
            "average_attendance": f"{avg_att}%",
            "high_risk_students_count": 12,
            "total_placed_final_year": placed_count
        },
        "faculty_metrics": {
            "total_faculty": total_faculty,
            "average_experience": "9.4 years",
            "high_workload_count": 3
        },
        "infrastructure_metrics": {
            "total_classrooms": total_classrooms,
            "total_labs": total_labs,
            "total_equipment": equip_total,
            "faulty_equipment": equip_faulty,
            "lab_utilization_average": "78.8%"
        },
        "critical_alerts": [{
            "title": a.title,
            "severity": a.severity,
            "description": a.description
        } for a in critical_alerts],
        "ai_insights": [{
            "title": i.title,
            "type": i.insight_type,
            "evidence": i.evidence,
            "recommendation": i.recommendation
        } for i in insights],
        "recommended_actions": [{
            "title": r.title,
            "priority": r.priority,
            "description": r.description
        } for r in recommendations],
        "upcoming_events": [{
            "title": e.title,
            "type": e.event_type,
            "start_date": str(e.start_date.date()) if e.start_date else None,
            "location": e.location
        } for e in events]
    }
