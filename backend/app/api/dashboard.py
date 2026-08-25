from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.auth.auth import get_current_user
from app.models.user import User
from app.models.student import Student
from app.models.faculty import Faculty
from app.models.course import Course, Attendance, Mark, Assignment, Placement, Event
from app.models.infrastructure import Lab, Equipment
from app.models.analytics import Alert, AIInsight
from app.services.analytics import calculate_health_score

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("")
def get_dashboard(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    health = calculate_health_score(db)
    total_students = db.query(Student).count()
    total_faculty = db.query(Faculty).count()
    total_courses = db.query(Course).count()

    # Attendance
    total_att = db.query(Attendance).count()
    present_att = db.query(Attendance).filter(Attendance.status == "present").count()
    avg_attendance = round((present_att / max(total_att, 1)) * 100, 1)

    # CGPA
    avg_cgpa = round(db.query(func.avg(Student.cgpa)).scalar() or 0, 2)

    # Placements
    total_4th = db.query(Student).filter(Student.year == 4).count() or 1
    placed = db.query(Placement).filter(Placement.status == "placed").count()
    placement_rate = round((placed / total_4th) * 100, 1)

    # Alerts
    unread_alerts = db.query(Alert).filter(Alert.status == "unread").count()
    critical_alerts = db.query(Alert).filter(Alert.severity == "CRITICAL", Alert.status == "unread").all()

    # Infrastructure issues
    faulty_equip = db.query(func.sum(Equipment.faulty)).scalar() or 0

    # Recent insights
    insights = db.query(AIInsight).order_by(AIInsight.created_at.desc()).limit(5).all()

    # Events
    events = db.query(Event).order_by(Event.start_date).limit(6).all()

    # Attendance trend (simulated monthly data)
    attendance_trend = [
        {"month": "Mar", "value": 76}, {"month": "Apr", "value": 78},
        {"month": "May", "value": 74}, {"month": "Jun", "value": 80},
        {"month": "Jul", "value": 82}, {"month": "Aug", "value": avg_attendance},
    ]

    # CGPA trend
    cgpa_trend = [
        {"month": "Mar", "value": 7.5}, {"month": "Apr", "value": 7.6},
        {"month": "May", "value": 7.7}, {"month": "Jun", "value": 7.8},
        {"month": "Jul", "value": 7.82}, {"month": "Aug", "value": avg_cgpa},
    ]

    return {
        "health": health,
        "kpis": {
            "total_students": {"value": total_students, "trend": "+18", "label": "Students"},
            "total_faculty": {"value": total_faculty, "trend": "+2", "label": "Faculty"},
            "total_courses": {"value": total_courses, "trend": "0", "label": "Courses"},
            "avg_attendance": {"value": avg_attendance, "trend": "-2.1%", "label": "Avg Attendance"},
            "avg_cgpa": {"value": avg_cgpa, "trend": "+0.18", "label": "Avg CGPA"},
            "high_risk_students": {"value": 12, "trend": "-5", "label": "High Risk"},
            "placement_rate": {"value": placement_rate, "trend": "+8%", "label": "Placement Rate"},
            "infra_issues": {"value": int(faulty_equip), "trend": "+2", "label": "Infra Issues"},
        },
        "attendance_trend": attendance_trend,
        "cgpa_trend": cgpa_trend,
        "critical_alerts": [{"id": a.id, "title": a.title, "severity": a.severity,
                             "description": a.description, "created_at": str(a.created_at)} for a in critical_alerts],
        "insights": [{"id": i.id, "type": i.insight_type, "severity": i.severity,
                      "title": i.title, "description": i.description,
                      "recommendation": i.recommendation} for i in insights],
        "events": [{"id": e.id, "title": e.title, "type": e.event_type,
                    "start_date": str(e.start_date) if e.start_date else None,
                    "location": e.location} for e in events],
        "unread_alerts": unread_alerts,
    }
