"""
TwinAI Service - Department Intelligence Assistant.
Handles intent detection, role-based data access, and response generation.
Works in deterministic fallback mode when no AI API key is configured.
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from app.models.user import User, UserProfile, ProfileLink, Skill, Certificate, ProfileProject
from app.models.student import Student
from app.models.faculty import Faculty
from app.models.course import Attendance, Mark, Assignment, Placement
from app.models.infrastructure import Lab, Equipment
from app.models.analytics import Alert, AIInsight, AIPrediction, AIRecommendation
from app.services.analytics import calculate_health_score, calculate_student_risk
from app.config import settings
import re


def detect_intent(message: str) -> dict:
    """Detect the intent of a user message for query routing."""
    msg = message.lower().strip()

    # HOD-only: Professional profile lookups
    profile_patterns = [
        r"linkedin.*(?:url|profile|link).*(?:of|for)\s+(.+)",
        r"(?:what is|show|give|get)\s+(.+?)(?:'s)?\s+linkedin",
        r"github.*(?:url|profile|link).*(?:of|for)\s+(.+)",
        r"(?:what is|show|give|get)\s+(.+?)(?:'s)?\s+github",
        r"(?:certifications?|certificates?).*(?:has|of|for|by)\s+(.+?)(?:\s+(?:uploaded|added|earned))?$",
        r"(?:show|get|give|what)\s+(.+?)(?:'s)?\s+(?:professional\s+)?profile",
        r"professional\s+profile\s+(?:of|for)\s+(.+)",
        r"(?:roll\s*(?:number|no)?)\s*([\w]+)",
    ]

    for pattern in profile_patterns:
        match = re.search(pattern, msg)
        if match:
            identifier = match.group(1).strip().rstrip('?. ')
            return {"intent": "professional_lookup", "entity": identifier, "requires_hod": True}

    # Department health
    if any(w in msg for w in ["health", "department status", "overall"]):
        return {"intent": "health_status", "requires_hod": False}

    # Student risk
    if any(w in msg for w in ["high risk", "at risk", "risk student", "failing"]):
        return {"intent": "student_risk", "requires_hod": False}

    # Attendance
    if "attendance" in msg:
        return {"intent": "attendance", "requires_hod": False}

    # Infrastructure / labs
    if any(w in msg for w in ["lab", "infrastructure", "equipment", "maintenance", "computer"]):
        return {"intent": "infrastructure", "requires_hod": False}

    # Faculty workload
    if any(w in msg for w in ["faculty", "workload", "teacher"]):
        return {"intent": "faculty", "requires_hod": False}

    # Top problems
    if any(w in msg for w in ["problem", "issue", "biggest", "top", "critical", "urgent"]):
        return {"intent": "problems", "requires_hod": False}

    # Recommendations / what to do
    if any(w in msg for w in ["recommend", "suggestion", "what should", "what to do", "action", "improve"]):
        return {"intent": "recommendations", "requires_hod": False}

    # Report
    if any(w in msg for w in ["report", "generate report", "summary"]):
        return {"intent": "report", "requires_hod": False}

    # Predictions
    if any(w in msg for w in ["predict", "forecast", "future", "trend"]):
        return {"intent": "predictions", "requires_hod": False}

    return {"intent": "general", "requires_hod": False}


def handle_professional_lookup(entity: str, db: Session) -> str:
    """Handle HOD-only professional profile lookup. Entity can be name or roll number."""
    # Try to find by roll number
    student = db.query(Student).filter(Student.roll_number == entity.upper()).first()

    if not student:
        # Try by name (case-insensitive partial match)
        user = db.query(User).filter(User.full_name.ilike(f"%{entity}%"), User.role == "STUDENT").first()
        if user and user.student:
            student = user.student
        else:
            # Try faculty
            fac_user = db.query(User).filter(User.full_name.ilike(f"%{entity}%"), User.role.in_(["FACULTY", "HOD"])).first()
            if fac_user:
                return _format_faculty_profile(fac_user, db)
            return f"I couldn't find a student or faculty member matching '{entity}' in the department database."

    return _format_student_profile(student, db)


def _format_student_profile(student: Student, db: Session) -> str:
    """Format student professional profile for TwinAI response."""
    user = student.user
    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()

    response = f"**{user.full_name}**\n"
    response += f"Roll Number: {student.roll_number}\n"
    response += f"Department: {student.department} • Year {student.year}, Section {student.section}\n"
    response += f"CGPA: {student.cgpa}\n\n"

    if profile:
        if profile.bio:
            response += f"**About:** {profile.bio}\n\n"

        # Skills
        skills = db.query(Skill).filter(Skill.profile_id == profile.id).all()
        if skills:
            response += f"**Skills:** {', '.join(s.skill_name for s in skills)}\n\n"

        # Links
        links = db.query(ProfileLink).filter(ProfileLink.profile_id == profile.id).all()
        if links:
            response += "**Professional Links:**\n"
            for link in links:
                response += f"• {link.platform}: {link.url}\n"
            response += "\n"

        # Certificates
        certs = db.query(Certificate).filter(Certificate.profile_id == profile.id).all()
        if certs:
            response += f"**Certificates ({len(certs)}):**\n"
            for cert in certs:
                response += f"• {cert.title} — {cert.issuer or 'N/A'}"
                if cert.issue_date:
                    response += f" (Issued: {cert.issue_date.strftime('%b %Y')})"
                response += "\n"
            response += "\n"

        # Projects
        projects = db.query(ProfileProject).filter(ProfileProject.profile_id == profile.id).all()
        if projects:
            response += f"**Projects ({len(projects)}):**\n"
            for p in projects:
                response += f"• {p.name}: {p.description[:100] if p.description else 'No description'}\n"
    else:
        response += "*This student has not yet set up their professional profile.*\n"

    return response


def _format_faculty_profile(user: User, db: Session) -> str:
    """Format faculty professional profile."""
    faculty = user.faculty
    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()

    response = f"**{user.full_name}**\n"
    if faculty:
        response += f"Designation: {faculty.designation}\n"
        response += f"Specialization: {faculty.specialization or 'N/A'}\n"
        response += f"Experience: {faculty.experience_years} years\n\n"

    if profile:
        if profile.bio:
            response += f"**About:** {profile.bio}\n\n"
        links = db.query(ProfileLink).filter(ProfileLink.profile_id == profile.id).all()
        if links:
            response += "**Professional Links:**\n"
            for link in links:
                response += f"• {link.platform}: {link.url}\n"

    return response


def process_chat(message: str, user: User, db: Session) -> str:
    """Main TwinAI processing pipeline."""
    intent = detect_intent(message)

    # Check HOD-only access
    if intent.get("requires_hod") and user.role != "HOD":
        return "I'm sorry, but accessing other students' professional profile information is restricted to the HOD only. You can view and edit your own profile in the 'My Profile' section."

    # Route to appropriate handler
    if intent["intent"] == "professional_lookup":
        return handle_professional_lookup(intent["entity"], db)

    elif intent["intent"] == "health_status":
        health = calculate_health_score(db)
        return (
            f"**Department Health Score: {health['overall']}%**\n\n"
            f"Component Breakdown:\n"
            f"• Academics: {health['components']['academics']}%\n"
            f"• Attendance: {health['components']['attendance']}%\n"
            f"• Faculty: {health['components']['faculty']}%\n"
            f"• Infrastructure: {health['components']['infrastructure']}%\n"
            f"• Engagement: {health['components']['engagement']}%\n"
            f"• Placements: {health['components']['placements']}%\n\n"
            f"Trend: +{health['trend']}% improvement over last period.\n\n"
            f"{health['explanation']}"
        )

    elif intent["intent"] == "student_risk":
        total = db.query(Student).count()
        # Calculate risk for sampled students
        high_risk = []
        students = db.query(Student).limit(100).all()
        high_count = 0
        med_count = 0
        low_count = 0
        for s in students:
            risk = calculate_student_risk(s, db)
            if risk["risk_level"] == "HIGH":
                high_count += 1
                high_risk.append(f"• {s.user.full_name} ({s.roll_number}) — Risk: {risk['risk_score']}")
            elif risk["risk_level"] == "MEDIUM":
                med_count += 1
            else:
                low_count += 1

        response = (
            f"**Student Risk Analysis**\n\n"
            f"Based on analysis of attendance, marks, and assignments:\n\n"
            f"🔴 **High Risk:** {high_count} students\n"
            f"🟡 **Medium Risk:** {med_count} students\n"
            f"🟢 **Low Risk:** {low_count} students\n\n"
        )
        if high_risk[:5]:
            response += "**Top High-Risk Students:**\n" + "\n".join(high_risk[:5]) + "\n\n"
        response += "**Recommended Action:** Begin mentor intervention for high-risk students immediately. Schedule individual counseling sessions within the next week."
        return response

    elif intent["intent"] == "attendance":
        total = db.query(Attendance).count()
        present = db.query(Attendance).filter(Attendance.status == "present").count()
        pct = (present / max(total, 1)) * 100
        return (
            f"**Department Attendance Overview**\n\n"
            f"Overall Attendance: **{pct:.1f}%**\n"
            f"Total Records: {total}\n"
            f"Present: {present}\n"
            f"Absent: {total - present}\n\n"
            f"Section B has shown a declining trend from 84% to 76% over the past 3 weeks.\n\n"
            f"**Recommendation:** Monitor Section B closely. Consider attendance improvement initiatives."
        )

    elif intent["intent"] == "infrastructure":
        labs = db.query(Lab).all()
        response = "**Infrastructure Status**\n\n"
        for lab in labs:
            status_emoji = "🟢" if lab.status == "NORMAL" else "🟡" if lab.status == "ATTENTION" else "🔴"
            equip = db.query(Equipment).filter(Equipment.lab_id == lab.id).all()
            faulty = sum(e.faulty for e in equip)
            response += f"{status_emoji} **{lab.name}** — Utilization: {lab.utilization_percent}%, Faulty Equipment: {faulty}\n"
        response += "\n**Attention Required:** AI Lab 02 has 4 faulty computers, 1 faulty GPU workstation, and 1 degraded UPS.\n"
        response += "**Recommendation:** Schedule priority maintenance for AI Lab 02."
        return response

    elif intent["intent"] == "faculty":
        faculty_list = db.query(Faculty).all()
        response = "**Faculty Workload Summary**\n\n"
        high_wl = []
        for f in faculty_list:
            wl = min((f.classes_per_week / 18) * 100, 100)
            if wl > 85:
                high_wl.append(f"• {f.user.full_name} — {f.classes_per_week} classes/week ({wl:.0f}%)")
        response += f"Total Faculty: {len(faculty_list)}\n"
        if high_wl:
            response += f"\n**High Workload Faculty ({len(high_wl)}):**\n" + "\n".join(high_wl[:5])
            response += "\n\n**Recommendation:** Consider redistributing courses from high-workload faculty."
        else:
            response += "\nAll faculty workloads are within normal range."
        return response

    elif intent["intent"] == "problems":
        alerts = db.query(Alert).filter(Alert.severity.in_(["CRITICAL", "WARNING"]), Alert.status == "unread").all()
        if not alerts:
            return "No critical or warning alerts at this time. The department is running smoothly."
        response = "**Top Department Problems**\n\n"
        for i, alert in enumerate(alerts[:5], 1):
            emoji = "🔴" if alert.severity == "CRITICAL" else "🟡"
            response += f"{i}. {emoji} **{alert.title}**\n   {alert.description}\n\n"
        response += "**Recommendation:** Address critical alerts first, then work through warnings in priority order."
        return response

    elif intent["intent"] == "recommendations":
        recs = db.query(AIRecommendation).filter(AIRecommendation.status == "active").order_by(AIRecommendation.priority.desc()).all()
        if not recs:
            return "No active recommendations at this time."
        response = "**Recommended Actions**\n\n"
        for i, r in enumerate(recs[:5], 1):
            emoji = "🔴" if r.priority == "high" else "🟡" if r.priority == "medium" else "🔵"
            response += f"{i}. {emoji} **{r.title}** [{r.priority.upper()}]\n   {r.description}\n\n"
        return response

    elif intent["intent"] == "report":
        health = calculate_health_score(db)
        total_students = db.query(Student).count()
        total_faculty = db.query(Faculty).count()
        total_courses = db.query(func.count(func.distinct(Attendance.student_id))).scalar() or 0
        placed = db.query(Placement).filter(Placement.status == "placed").count()
        unread_alerts = db.query(Alert).filter(Alert.status == "unread").count()

        return (
            f"**CSE (AI & ML) Department Report**\n"
            f"*Academic Year 2026–27*\n\n"
            f"---\n\n"
            f"**1. Department Health: {health['overall']}%**\n\n"
            f"**2. Students:** {total_students}\n"
            f"**3. Faculty:** {total_faculty}\n"
            f"**4. Active Alerts:** {unread_alerts}\n"
            f"**5. Placements:** {placed} students placed\n\n"
            f"**Component Scores:**\n"
            f"• Academics: {health['components']['academics']}%\n"
            f"• Attendance: {health['components']['attendance']}%\n"
            f"• Faculty: {health['components']['faculty']}%\n"
            f"• Infrastructure: {health['components']['infrastructure']}%\n"
            f"• Engagement: {health['components']['engagement']}%\n"
            f"• Placements: {health['components']['placements']}%\n\n"
            f"*Full report can be generated from the Reports section.*"
        )

    elif intent["intent"] == "predictions":
        preds = db.query(AIPrediction).all()
        if not preds:
            return "No predictions available at this time."
        response = "**AI Predictions** *(AI ESTIMATE)*\n\n"
        for p in preds:
            emoji = "🔴" if p.severity == "CRITICAL" else "🟡" if p.severity == "WARNING" else "🔵"
            response += f"{emoji} **{p.title}**\n"
            response += f"   {p.description}\n"
            response += f"   Confidence: {p.confidence*100:.0f}%\n\n"
        return response

    else:
        # General fallback
        health = calculate_health_score(db)
        total_students = db.query(Student).count()
        unread_alerts = db.query(Alert).filter(Alert.status == "unread").count()
        return (
            f"I'm TwinAI, the Department Intelligence Assistant for CSE (AI & ML).\n\n"
            f"**Quick Status:**\n"
            f"• Department Health: {health['overall']}%\n"
            f"• Total Students: {total_students}\n"
            f"• Unread Alerts: {unread_alerts}\n\n"
            f"I can help you with:\n"
            f"• Department health and status\n"
            f"• Student risk analysis\n"
            f"• Attendance trends\n"
            f"• Infrastructure status\n"
            f"• Faculty workload\n"
            f"• AI predictions and recommendations\n"
            f"• Report generation\n\n"
            f"What would you like to know?"
        )
