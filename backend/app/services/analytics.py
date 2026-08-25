from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.student import Student
from app.models.faculty import Faculty
from app.models.course import Course, Attendance, Mark, Assignment, Placement
from app.models.infrastructure import Lab, Equipment
from app.models.analytics import Alert
from app.models.user import User


def calculate_health_score(db: Session) -> dict:
    """Calculate department health score with component breakdown.
    Weights: Academic 25%, Attendance 20%, Faculty 15%, Infrastructure 15%, Engagement 10%, Placement 15%
    """
    # Academic Performance (25%) - based on average CGPA relative to max
    avg_cgpa = db.query(func.avg(Student.cgpa)).scalar() or 7.0
    academic_score = min((avg_cgpa / 10.0) * 100, 100)

    # Attendance (20%) - based on present ratio
    total_att = db.query(Attendance).count()
    present_att = db.query(Attendance).filter(Attendance.status == "present").count()
    attendance_score = (present_att / max(total_att, 1)) * 100

    # Faculty Performance (15%) - inverse of overloaded faculty ratio
    total_faculty = db.query(Faculty).count() or 1
    overloaded = db.query(Faculty).filter(Faculty.classes_per_week > 15).count()
    faculty_score = max(100 - (overloaded / total_faculty * 50), 60)

    # Infrastructure (15%) - based on equipment health
    total_equip = db.query(func.sum(Equipment.total_quantity)).scalar() or 1
    faulty_equip = db.query(func.sum(Equipment.faulty)).scalar() or 0
    infra_score = max(100 - (faulty_equip / max(total_equip, 1) * 200), 50)

    # Student Engagement (10%) - based on assignment completion
    total_assign = db.query(Assignment).count() or 1
    completed = db.query(Assignment).filter(Assignment.status.in_(["submitted", "late"])).count()
    engagement_score = (completed / total_assign) * 100

    # Placement (15%)
    total_4th_year = db.query(Student).filter(Student.year == 4).count() or 1
    placed = db.query(Placement).filter(Placement.status == "placed").count()
    placement_score = min((placed / total_4th_year) * 100, 100)

    # Weighted total
    overall = (
        academic_score * 0.25 +
        attendance_score * 0.20 +
        faculty_score * 0.15 +
        infra_score * 0.15 +
        engagement_score * 0.10 +
        placement_score * 0.15
    )

    return {
        "overall": round(overall, 1),
        "components": {
            "academics": round(academic_score, 1),
            "attendance": round(attendance_score, 1),
            "faculty": round(faculty_score, 1),
            "infrastructure": round(infra_score, 1),
            "engagement": round(engagement_score, 1),
            "placements": round(placement_score, 1),
        },
        "weights": {
            "academics": 25,
            "attendance": 20,
            "faculty": 15,
            "infrastructure": 15,
            "engagement": 10,
            "placements": 15,
        },
        "trend": 4.2,  # Positive trend
        "explanation": "Department health is calculated from 6 weighted components covering academic performance, attendance patterns, faculty workload balance, infrastructure condition, student engagement, and placement outcomes."
    }


def calculate_student_risk(student: Student, db: Session) -> dict:
    """Calculate risk score for a student. Returns score 0-100 and classification."""
    # Attendance score (30%)
    total_att = db.query(Attendance).filter(Attendance.student_id == student.id).count()
    present = db.query(Attendance).filter(Attendance.student_id == student.id, Attendance.status == "present").count()
    att_pct = (present / max(total_att, 1)) * 100
    att_risk = max(100 - att_pct, 0)  # Lower attendance = higher risk

    # Internal marks (25%)
    marks = db.query(Mark).filter(Mark.student_id == student.id).all()
    if marks:
        avg_marks_pct = sum(m.obtained_marks / max(m.max_marks, 1) * 100 for m in marks) / len(marks)
    else:
        avg_marks_pct = 50
    marks_risk = max(100 - avg_marks_pct, 0)

    # Assignment completion (15%)
    assignments = db.query(Assignment).filter(Assignment.student_id == student.id).all()
    if assignments:
        completed = sum(1 for a in assignments if a.status in ["submitted"])
        assign_pct = (completed / len(assignments)) * 100
    else:
        assign_pct = 50
    assign_risk = max(100 - assign_pct, 0)

    # Previous academic performance - CGPA (15%)
    cgpa_risk = max(100 - (student.cgpa / 10 * 100), 0)

    # Subject performance (15%) - variance in marks
    if marks:
        mark_pcts = [m.obtained_marks / max(m.max_marks, 1) * 100 for m in marks]
        low_subjects = sum(1 for p in mark_pcts if p < 40)
        subject_risk = min(low_subjects * 25, 100)
    else:
        subject_risk = 30

    # Weighted risk score
    risk_score = (
        att_risk * 0.30 +
        marks_risk * 0.25 +
        assign_risk * 0.15 +
        cgpa_risk * 0.15 +
        subject_risk * 0.15
    )
    risk_score = round(min(max(risk_score, 0), 100), 1)

    # Classification
    if risk_score >= 70:
        level = "HIGH"
    elif risk_score >= 40:
        level = "MEDIUM"
    else:
        level = "LOW"

    # Generate risk factors
    factors = []
    if att_pct < 75:
        factors.append({"factor": "Low Attendance", "value": f"{att_pct:.0f}%", "severity": "high" if att_pct < 65 else "medium"})
    if avg_marks_pct < 50:
        factors.append({"factor": "Low Internal Marks", "value": f"{avg_marks_pct:.0f}%", "severity": "high" if avg_marks_pct < 40 else "medium"})
    if assign_pct < 60:
        factors.append({"factor": "Poor Assignment Completion", "value": f"{assign_pct:.0f}%", "severity": "high" if assign_pct < 50 else "medium"})
    if student.cgpa < 6.5:
        factors.append({"factor": "Low CGPA", "value": str(student.cgpa), "severity": "high" if student.cgpa < 6.0 else "medium"})

    # Recommended actions
    actions = []
    if risk_score >= 70:
        actions.extend(["Immediate mentor intervention required", "Schedule individual counseling session"])
    if att_pct < 75:
        actions.append("Attendance improvement plan needed")
    if avg_marks_pct < 50:
        actions.append("Academic support and tutoring recommended")
    if assign_pct < 60:
        actions.append("Assignment monitoring and follow-up required")
    if not actions:
        actions.append("Continue regular monitoring")

    return {
        "risk_score": risk_score,
        "risk_level": level,
        "attendance_pct": round(att_pct, 1),
        "marks_pct": round(avg_marks_pct, 1),
        "assignment_pct": round(assign_pct, 1),
        "cgpa": student.cgpa,
        "factors": factors,
        "actions": actions,
        "explanation": f"Risk score of {risk_score} is based on weighted analysis: Attendance ({att_pct:.0f}%), Internal Marks ({avg_marks_pct:.0f}%), Assignment Completion ({assign_pct:.0f}%), CGPA ({student.cgpa}), and Subject Performance."
    }
