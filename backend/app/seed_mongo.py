"""
Seed script to initialize MongoDB collections with Department Digital Twin data
"""
from pymongo import MongoClient
from app.config import settings
from datetime import datetime

def seed_mongodb():
    print(f"Connecting to MongoDB Atlas: {settings.MONGODB_URI[:35]}...")
    client = MongoClient(settings.MONGODB_URI)
    db = client[settings.MONGODB_DB_NAME]

    # 1. Department Overview Collection
    department_meta = {
        "_id": "department_overview",
        "institution": "Vaagdevi College of Engineering",
        "department": "Computer Science & Engineering (AI & ML)",
        "hod": "Dr. Thanveer Jahan",
        "hod_email": "thanveerjhan@college.com",
        "academic_year": "2026–27",
        "health_score": 87.4,
        "total_students": 642,
        "total_faculty": 28,
        "total_labs": 5,
        "total_classrooms": 18,
        "last_synced": datetime.utcnow()
    }
    db.department.replace_one({"_id": "department_overview"}, department_meta, upsert=True)
    print("[OK] Seeded department overview")
    # 2. Students Collection
    students = [
        {"roll_number": "23V91A7301", "name": "Rahul Sharma", "year": 3, "section": "A", "cgpa": 8.74, "attendance": 88.2, "risk": "LOW", "status": "Placed (TCS Digital)"},
        {"roll_number": "23V91A7302", "name": "Sneha Reddy", "year": 3, "section": "A", "cgpa": 9.12, "attendance": 94.5, "risk": "LOW", "status": "Placed (Amazon - 24 LPA)"},
        {"roll_number": "23V91A7303", "name": "Vikram Aditya", "year": 3, "section": "B", "cgpa": 6.42, "attendance": 64.0, "risk": "HIGH", "status": "Mentoring In Progress"},
        {"roll_number": "23V91A7304", "name": "Ananya Rao", "year": 3, "section": "A", "cgpa": 8.35, "attendance": 82.0, "risk": "LOW", "status": "Eligible"},
        {"roll_number": "23V91A7305", "name": "Karthik Varma", "year": 3, "section": "B", "cgpa": 7.15, "attendance": 72.5, "risk": "MEDIUM", "status": "Eligible"},
        {"roll_number": "23V91A7306", "name": "Pooja Hegde", "year": 3, "section": "A", "cgpa": 8.90, "attendance": 91.0, "risk": "LOW", "status": "Placed (Infosys SE)"},
        {"roll_number": "23V91A7307", "name": "Sai Charan Teja", "year": 3, "section": "A", "cgpa": 9.25, "attendance": 96.0, "risk": "LOW", "status": "Placed (Microsoft - 32 LPA)"},
        {"roll_number": "23V91A7308", "name": "Divya Bhavani", "year": 3, "section": "B", "cgpa": 6.20, "attendance": 61.5, "risk": "HIGH", "status": "Special Remedial Assigned"},
        {"roll_number": "23V91A7309", "name": "Manoj Kumar", "year": 3, "section": "B", "cgpa": 7.45, "attendance": 76.0, "risk": "MEDIUM", "status": "Eligible"},
        {"roll_number": "23V91A7310", "name": "Keerthi Suresh", "year": 3, "section": "A", "cgpa": 8.60, "attendance": 89.0, "risk": "LOW", "status": "Placed (Cognizant GenAI)"}
    ]
    for s in students:
        db.students.replace_one({"roll_number": s["roll_number"]}, s, upsert=True)
    print(f"[OK] Seeded {len(students)} student records in MongoDB")

    # 3. Faculty Collection
    faculty = [
        {"name": "Dr. Thanveer Jahan", "designation": "Professor & Head of Department", "email": "thanveerjhan@college.com", "experience": 18, "publications": 34, "rating": 4.85, "courses": ["Advanced Deep Learning", "AI Ethics & Governance"]},
        {"name": "Dr. P. Ramesh Kumar", "designation": "Associate Professor", "email": "ramesh.kumar@college.demo", "experience": 12, "publications": 18, "rating": 4.70, "courses": ["Natural Language Processing", "Machine Learning"]},
        {"name": "Dr. M. Sravani", "designation": "Associate Professor", "email": "sravani.m@college.demo", "experience": 10, "publications": 15, "rating": 4.65, "courses": ["Computer Vision", "Digital Image Processing"]},
        {"name": "Mr. B. Rajeshwar", "designation": "Assistant Professor", "email": "rajeshwar.b@college.demo", "experience": 7, "publications": 8, "rating": 4.55, "courses": ["Reinforcement Learning", "Python for Data Science"]},
        {"name": "Mrs. K. Sunitha", "designation": "Assistant Professor", "email": "sunitha.k@college.demo", "experience": 6, "publications": 6, "rating": 4.60, "courses": ["Cloud Computing", "AI Application Lab"]}
    ]
    for f in faculty:
        db.faculty.replace_one({"email": f["email"]}, f, upsert=True)
    print(f"[OK] Seeded {len(faculty)} faculty records in MongoDB")

    # 4. Infrastructure / Labs Collection
    labs = [
        {"id": 1, "name": "AI Research Lab 01", "block": "Block A", "floor": 2, "capacity": 40, "occupancy": 38, "status": "NORMAL", "temp": 22.4, "power_kw": 14.8},
        {"id": 2, "name": "Deep Learning Lab 02", "block": "Block A", "floor": 2, "capacity": 40, "occupancy": 34, "status": "ATTENTION", "temp": 26.8, "power_kw": 18.2},
        {"id": 3, "name": "Computer Vision Lab 03", "block": "Block A", "floor": 1, "capacity": 40, "occupancy": 32, "status": "NORMAL", "temp": 23.0, "power_kw": 12.5},
        {"id": 4, "name": "NLP & Cloud IoT Lab 04", "block": "Block A", "floor": 1, "capacity": 40, "occupancy": 36, "status": "NORMAL", "temp": 22.8, "power_kw": 13.1},
        {"id": 5, "name": "High-Performance Cluster Lab 05", "block": "Block A", "floor": 3, "capacity": 40, "occupancy": 28, "status": "NORMAL", "temp": 21.5, "power_kw": 22.0}
    ]
    for l in labs:
        db.labs.replace_one({"id": l["id"]}, l, upsert=True)
    print(f"[OK] Seeded {len(labs)} lab records in MongoDB")

    # 5. Alerts Collection
    alerts = [
        {"id": 1, "title": "Attendance drop in CSE (AI & ML) Sec-B", "severity": "CRITICAL", "category": "Academic", "status": "active", "created_at": datetime.utcnow()},
        {"id": 2, "title": "GPU Server Overheating - AI Lab 02", "severity": "CRITICAL", "category": "Infrastructure", "status": "active", "created_at": datetime.utcnow()},
        {"id": 3, "title": "Lab 03 Projector Lamp Fault", "severity": "WARNING", "category": "Hardware", "status": "active", "created_at": datetime.utcnow()}
    ]
    for a in alerts:
        db.alerts.replace_one({"id": a["id"]}, a, upsert=True)
    print(f"[OK] Seeded {len(alerts)} active alerts in MongoDB")

    print("\nSUCCESS: All collections seeded in MongoDB Atlas database: 'department_digital_twin'!")

if __name__ == "__main__":
    seed_mongodb()
