"""
Comprehensive seed script for Department Digital Twin.
Creates realistic demo data for Vaagdevi College of Engineering - CSE (AI & ML).
"""
import random
import sys
import os
import io

if sys.stdout and hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr and hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


from datetime import datetime, timedelta
from app.database import engine, SessionLocal, Base
from app.models.user import User, UserProfile, ProfileLink, Skill, Certificate, ProfileProject
from app.models.student import Student
from app.models.faculty import Faculty
from app.models.course import Course, CourseAssignment, Enrollment, Attendance, Mark, Assignment, Placement, Event
from app.models.infrastructure import Classroom, Lab, Equipment, Maintenance
from app.models.analytics import Alert, AIPrediction, AIRecommendation, AIInsight
from app.auth.auth import hash_password

random.seed(42)

FIRST_NAMES_MALE = ["Rahul", "Arjun", "Kiran", "Vikram", "Ravi", "Suresh", "Anil", "Sanjay", "Pradeep", "Ramesh",
    "Venkat", "Krishna", "Mohan", "Ganesh", "Naveen", "Manoj", "Rajesh", "Ashok", "Chandra", "Deepak",
    "Harish", "Jagadeesh", "Lokesh", "Mahesh", "Naresh", "Pavan", "Rakesh", "Srikanth", "Tarun", "Uday",
    "Varun", "Abhi", "Bharath", "Dinesh", "Gopal", "Hari", "Ishaan", "Jay", "Kamal", "Lakshman"]

FIRST_NAMES_FEMALE = ["Priya", "Sneha", "Divya", "Ananya", "Keerthi", "Meena", "Lakshmi", "Swathi", "Pooja", "Kavya",
    "Bhavani", "Deepika", "Geeta", "Harini", "Isha", "Jyothi", "Karuna", "Lalitha", "Madhavi", "Nandini",
    "Padma", "Radha", "Saritha", "Tejaswi", "Uma", "Vasanthi", "Yamini", "Amrutha", "Chandana", "Durga"]

LAST_NAMES = ["Kumar", "Sharma", "Reddy", "Patel", "Gupta", "Singh", "Rao", "Verma", "Naidu", "Iyer",
    "Chowdary", "Mishra", "Jain", "Pillai", "Nair", "Das", "Bose", "Roy", "Mehta", "Shah",
    "Prasad", "Murthy", "Srinivas", "Raju", "Devi", "Kulkarni", "Deshmukh", "Patil", "Joshi", "Agarwal"]

SKILLS_POOL = ["Python", "Java", "C++", "JavaScript", "React", "Node.js", "Machine Learning", "Deep Learning",
    "TensorFlow", "PyTorch", "SQL", "MongoDB", "Git", "Docker", "AWS", "Azure", "Data Science",
    "NLP", "Computer Vision", "Pandas", "NumPy", "Scikit-learn", "Flask", "Django", "HTML/CSS",
    "TypeScript", "Kubernetes", "Linux", "R", "MATLAB", "Power BI", "Tableau", "OpenCV",
    "Keras", "Spark", "Hadoop", "REST API", "GraphQL", "Redis", "PostgreSQL"]

CERT_TITLES = [
    ("Machine Learning Specialization", "Coursera - Stanford", ["Machine Learning", "Python"]),
    ("Deep Learning Specialization", "Coursera - deeplearning.ai", ["Deep Learning", "TensorFlow"]),
    ("AWS Cloud Practitioner", "Amazon Web Services", ["AWS", "Cloud"]),
    ("Azure AI Fundamentals", "Microsoft", ["Azure", "AI"]),
    ("Python for Data Science", "IBM", ["Python", "Data Science"]),
    ("TensorFlow Developer Certificate", "Google", ["TensorFlow", "Deep Learning"]),
    ("Data Analytics Professional", "Google", ["Data Science", "SQL"]),
    ("Full Stack Web Development", "Udemy", ["React", "Node.js"]),
    ("Natural Language Processing", "Coursera", ["NLP", "Python"]),
    ("Computer Vision Nanodegree", "Udacity", ["Computer Vision", "OpenCV"]),
]

COURSE_LIST = [
    ("CS601", "Artificial Intelligence", 3, 1, "Theory"), ("CS602", "Machine Learning", 4, 1, "Theory"),
    ("CS603", "Deep Learning", 3, 1, "Theory"), ("CS604", "Natural Language Processing", 3, 1, "Theory"),
    ("CS605", "Computer Vision", 3, 1, "Theory"), ("CS606", "Data Structures & Algorithms", 4, 1, "Theory"),
    ("CS607", "Database Management Systems", 3, 1, "Theory"), ("CS608", "Operating Systems", 3, 1, "Theory"),
    ("CS609", "Computer Networks", 3, 1, "Theory"), ("CS610", "Software Engineering", 3, 1, "Theory"),
    ("CS611", "Web Technologies", 3, 2, "Theory"), ("CS612", "Cloud Computing", 3, 2, "Theory"),
    ("CS613", "Big Data Analytics", 3, 2, "Theory"), ("CS614", "Cyber Security", 3, 2, "Theory"),
    ("CS615", "Internet of Things", 3, 2, "Theory"), ("CS616", "Reinforcement Learning", 3, 2, "Theory"),
    ("CS617", "Robotics & Automation", 3, 2, "Theory"), ("CS618", "Blockchain Technology", 3, 2, "Theory"),
    ("CS619", "Edge Computing", 3, 3, "Theory"), ("CS620", "Quantum Computing Basics", 3, 3, "Theory"),
    ("CS621", "Ethical AI", 2, 3, "Theory"), ("CS622", "Research Methodology", 2, 3, "Theory"),
    ("CS623", "Discrete Mathematics", 3, 3, "Theory"), ("CS624", "Probability & Statistics", 3, 3, "Theory"),
    ("CS625", "Linear Algebra for ML", 3, 3, "Theory"), ("CS626", "Optimization Techniques", 3, 3, "Theory"),
    ("CSL601", "AI Lab", 2, 1, "Lab"), ("CSL602", "ML Lab", 2, 1, "Lab"),
    ("CSL603", "Deep Learning Lab", 2, 1, "Lab"), ("CSL604", "NLP Lab", 2, 1, "Lab"),
    ("CSL605", "Data Science Lab", 2, 2, "Lab"), ("CSL606", "Cloud Computing Lab", 2, 2, "Lab"),
    ("CSL607", "Web Technologies Lab", 2, 2, "Lab"), ("CSL608", "IoT Lab", 2, 2, "Lab"),
    ("CS627", "Design Thinking", 2, 4, "Theory"), ("CS628", "Generative AI", 3, 4, "Theory"),
    ("CS629", "MLOps", 3, 4, "Theory"), ("CS630", "AI Product Management", 2, 4, "Theory"),
    ("CSL609", "Capstone Project", 4, 4, "Lab"), ("CS631", "Technical Communication", 2, 4, "Theory"),
    ("CS632", "Industry Internship", 4, 4, "Theory"), ("CS633", "Seminar & Presentation", 1, 4, "Theory"),
]

FACULTY_DATA = [
    ("Dr. Rajesh Sharma", "Professor & HOD", "Artificial Intelligence, Machine Learning", 22),
    ("Dr. Anitha Rao", "Professor", "Deep Learning, Neural Networks", 18),
    ("Dr. Venkat Reddy", "Professor", "Natural Language Processing", 16),
    ("Dr. Meena Kumari", "Associate Professor", "Computer Vision, Image Processing", 14),
    ("Dr. Srinivas Murthy", "Associate Professor", "Data Science, Big Data", 12),
    ("Dr. Padma Lakshmi", "Associate Professor", "Cloud Computing, Distributed Systems", 11),
    ("Dr. Ravi Teja", "Associate Professor", "Reinforcement Learning, Robotics", 10),
    ("Dr. Krishna Prasad", "Assistant Professor", "Cyber Security, Blockchain", 8),
    ("Dr. Deepika Jain", "Assistant Professor", "IoT, Edge Computing", 7),
    ("Dr. Suresh Babu", "Assistant Professor", "Software Engineering, DevOps", 7),
    ("Mr. Anil Kumar", "Assistant Professor", "Web Technologies, React", 6),
    ("Ms. Kavya Nair", "Assistant Professor", "Database Systems, SQL", 5),
    ("Mr. Harish Chandra", "Assistant Professor", "Operating Systems, Linux", 5),
    ("Ms. Swathi Reddy", "Assistant Professor", "Probability & Statistics", 4),
    ("Mr. Naveen Gupta", "Assistant Professor", "Discrete Mathematics", 4),
    ("Ms. Jyothi Sharma", "Assistant Professor", "Machine Learning, Python", 4),
    ("Mr. Tarun Verma", "Assistant Professor", "Data Structures, Algorithms", 3),
    ("Ms. Radha Krishnan", "Assistant Professor", "Computer Networks", 3),
    ("Mr. Pavan Reddy", "Assistant Professor", "Generative AI, LLMs", 3),
    ("Ms. Amrutha Devi", "Assistant Professor", "MLOps, Cloud", 2),
    ("Mr. Bharath Kumar", "Assistant Professor", "AI Ethics, Research Methods", 2),
    ("Ms. Chandana Rao", "Lab Instructor", "AI Lab, ML Lab", 5),
    ("Mr. Gopal Naidu", "Lab Instructor", "Deep Learning Lab, DS Lab", 4),
    ("Ms. Saritha Patel", "Lab Instructor", "NLP Lab, IoT Lab", 3),
    ("Mr. Dinesh Chowdary", "Lab Instructor", "Cloud Lab, Web Lab", 3),
    ("Mr. Lokesh Joshi", "Technical Assistant", "Lab Maintenance", 6),
    ("Ms. Lalitha Kumari", "Technical Assistant", "Systems Administration", 4),
    ("Mr. Uday Shankar", "Technical Assistant", "Network Administration", 3),
]


def seed_database():
    """Main seed function - creates all demo data."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        print("[SEED] Starting database seeding...")
        demo_pwd_hash = hash_password("Demo@123")

        # ========== USERS & ROLES ==========
        print("[SEED] Creating core users...")
        hod_user = User(email="hod@college.demo", password_hash=demo_pwd_hash,
                        full_name="Dr. Rajesh Sharma", role="HOD", is_active=True)
        admin_user = User(email="admin@college.demo", password_hash=demo_pwd_hash,
                          full_name="Admin User", role="ADMIN", is_active=True)
        faculty_user = User(email="faculty@college.demo", password_hash=demo_pwd_hash,
                            full_name="Dr. Anitha Rao", role="FACULTY", is_active=True)
        student_user = User(email="student@college.demo", password_hash=demo_pwd_hash,
                            full_name="Rahul Kumar", role="STUDENT", is_active=True)
        mgmt_user = User(email="management@college.demo", password_hash=demo_pwd_hash,
                         full_name="Management User", role="MANAGEMENT", is_active=True)

        db.add_all([hod_user, admin_user, faculty_user, student_user, mgmt_user])
        db.flush()


        # ========== FACULTY ==========
        print("  🏫 Creating faculty...")
        faculty_records = []
        faculty_users = [hod_user, faculty_user]  # HOD and the demo faculty user

        # Create remaining faculty users
        for i, (name, designation, spec, exp) in enumerate(FACULTY_DATA):
            if i == 0:  # HOD - already created
                fac = Faculty(user_id=hod_user.id, employee_id=f"FAC{1001+i}",
                              designation=designation, specialization=spec, experience_years=exp,
                              classes_per_week=random.randint(8, 16))
                faculty_records.append(fac)
            elif i == 1:  # Demo faculty
                fac = Faculty(user_id=faculty_user.id, employee_id=f"FAC{1001+i}",
                              designation=designation, specialization=spec, experience_years=exp,
                              classes_per_week=random.randint(10, 18))
                faculty_records.append(fac)
            else:
                fu = User(email=f"faculty{i}@college.demo", password_hash=demo_pwd_hash,
                          full_name=name, role="FACULTY", is_active=True)
                db.add(fu)
                db.flush()
                faculty_users.append(fu)
                fac = Faculty(user_id=fu.id, employee_id=f"FAC{1001+i}",
                              designation=designation, specialization=spec, experience_years=exp,
                              classes_per_week=random.randint(8, 18))
                faculty_records.append(fac)

        db.add_all(faculty_records)
        db.flush()

        # ========== COURSES ==========
        print("  📚 Creating courses...")
        course_records = []
        for code, name, credits, year, ctype in COURSE_LIST:
            c = Course(code=code, name=name, credits=credits, year=year,
                       semester=year*2-1, course_type=ctype)
            course_records.append(c)
        db.add_all(course_records)
        db.flush()

        # Assign faculty to courses
        for i, course in enumerate(course_records):
            fac_idx = i % len(faculty_records)
            ca = CourseAssignment(course_id=course.id, faculty_id=faculty_records[fac_idx].id,
                                 section=random.choice(["A", "B", "C"]))
            db.add(ca)
        db.flush()

        # ========== STUDENTS ==========
        print("  🎓 Creating students...")
        student_records = []
        student_users_list = []
        all_first_names = FIRST_NAMES_MALE + FIRST_NAMES_FEMALE
        sections = ["A", "B", "C"]
        years = [1, 2, 3, 4]
        year_weights = [180, 170, 160, 132]  # More in 1st year

        # Create demo student (Rahul Kumar) first
        demo_student = Student(
            user_id=student_user.id, roll_number="22A61A6701",
            year=2, section="A", semester=3, admission_year=2022, cgpa=6.8
        )
        db.add(demo_student)
        student_records.append(demo_student)
        student_users_list.append(student_user)
        db.flush()

        # Create the remaining students
        student_count = 0
        for yr_idx, year in enumerate(years):
            count = year_weights[yr_idx]
            for j in range(count):
                if student_count >= 641:  # Already have Rahul
                    break
                is_female = random.random() > 0.55
                first = random.choice(FIRST_NAMES_FEMALE if is_female else FIRST_NAMES_MALE)
                last = random.choice(LAST_NAMES)
                name = f"{first} {last}"
                roll = f"{24 - year + 1}A61A67{student_count+2:02d}" if student_count+2 < 100 else f"{24 - year + 1}A61A6{student_count+2:03d}"

                # Create varied CGPA - some high, some low, most average
                cgpa_rand = random.random()
                if cgpa_rand < 0.08:  # 8% very low
                    cgpa = round(random.uniform(4.5, 6.0), 2)
                elif cgpa_rand < 0.20:  # 12% low
                    cgpa = round(random.uniform(6.0, 7.0), 2)
                elif cgpa_rand < 0.65:  # 45% average
                    cgpa = round(random.uniform(7.0, 8.2), 2)
                elif cgpa_rand < 0.90:  # 25% good
                    cgpa = round(random.uniform(8.2, 9.0), 2)
                else:  # 10% excellent
                    cgpa = round(random.uniform(9.0, 9.8), 2)

                su = User(email=f"student{student_count+2}@college.demo",
                          password_hash=demo_pwd_hash,
                          full_name=name, role="STUDENT", is_active=True)
                db.add(su)
                db.flush()

                s = Student(user_id=su.id, roll_number=roll, year=year,
                            section=random.choice(sections), semester=year*2-1,
                            admission_year=2025-year+1, cgpa=cgpa)
                db.add(s)
                student_records.append(s)
                student_users_list.append(su)
                student_count += 1
            if student_count >= 641:
                break

        db.flush()
        print(f"    Created {len(student_records)} students")

        # ========== ATTENDANCE ==========
        print("  📋 Creating attendance records...")
        attendance_batch = []
        base_date = datetime(2026, 7, 1)
        for s in student_records[:100]:  # Detailed attendance for first 100
            att_rate = random.uniform(0.55, 0.98)
            if s.roll_number == "22A61A6701":  # Rahul - low attendance
                att_rate = 0.64
            for day in range(40):
                date = base_date + timedelta(days=day)
                if date.weekday() >= 5:
                    continue
                status = "present" if random.random() < att_rate else "absent"
                a = Attendance(student_id=s.id, date=date, status=status)
                attendance_batch.append(a)
        db.add_all(attendance_batch)
        db.flush()
        print(f"    Created {len(attendance_batch)} attendance records")

        # ========== MARKS ==========
        print("  📝 Creating marks...")
        marks_batch = []
        for s in student_records[:100]:
            for course in course_records[:8]:
                for exam in ["Internal-1", "Internal-2"]:
                    if s.roll_number == "22A61A6701":
                        obtained = round(random.uniform(30, 55), 1)
                    elif s.cgpa > 8.5:
                        obtained = round(random.uniform(70, 95), 1)
                    elif s.cgpa > 7.0:
                        obtained = round(random.uniform(55, 80), 1)
                    else:
                        obtained = round(random.uniform(35, 65), 1)
                    m = Mark(student_id=s.id, course_id=course.id, exam_type=exam,
                             max_marks=100, obtained_marks=obtained)
                    marks_batch.append(m)
        db.add_all(marks_batch)
        db.flush()

        # ========== ASSIGNMENTS ==========
        print("  📎 Creating assignments...")
        assign_batch = []
        for s in student_records[:100]:
            num_assignments = random.randint(5, 12)
            for a_idx in range(num_assignments):
                if s.roll_number == "22A61A6701":
                    status = random.choice(["submitted", "submitted", "late", "missing", "missing"])
                elif s.cgpa > 8:
                    status = random.choice(["submitted", "submitted", "submitted", "submitted", "late"])
                else:
                    status = random.choice(["submitted", "submitted", "late", "missing"])

                score = None
                if status == "submitted":
                    score = round(random.uniform(60, 95), 1)
                elif status == "late":
                    score = round(random.uniform(40, 70), 1)

                a = Assignment(student_id=s.id, title=f"Assignment {a_idx+1}",
                               status=status, score=score, max_score=100,
                               due_date=base_date + timedelta(days=random.randint(1, 50)))
                assign_batch.append(a)
        db.add_all(assign_batch)
        db.flush()

        # ========== ENROLLMENTS ==========
        print("  📖 Creating enrollments...")
        enroll_batch = []
        for s in student_records[:200]:
            year_courses = [c for c in course_records if c.year == s.year]
            for c in year_courses[:6]:
                e = Enrollment(student_id=s.id, course_id=c.id)
                enroll_batch.append(e)
        db.add_all(enroll_batch)
        db.flush()

        # ========== PLACEMENTS ==========
        print("  💼 Creating placements...")
        placed_students = [s for s in student_records if s.year == 4][:80]
        companies = [
            ("Google", "ML Engineer", 42.0), ("Microsoft", "Software Engineer", 38.0),
            ("Amazon", "Data Scientist", 35.0), ("TCS", "AI Developer", 8.5),
            ("Infosys", "Software Developer", 6.5), ("Wipro", "Data Analyst", 5.0),
            ("Accenture", "ML Associate", 7.0), ("Cognizant", "Software Engineer", 6.0),
            ("HCL", "AI Engineer", 5.5), ("Tech Mahindra", "Developer", 5.0),
            ("Deloitte", "Consultant", 12.0), ("IBM", "Data Scientist", 15.0),
            ("Capgemini", "Associate", 6.5), ("Zoho", "Software Developer", 8.0),
            ("Flipkart", "ML Engineer", 22.0),
        ]
        placement_batch = []
        for i, s in enumerate(placed_students):
            company, role, pkg = random.choice(companies)
            pkg_var = pkg * random.uniform(0.85, 1.15)
            p = Placement(student_id=s.id, company=company, role=role,
                          package_lpa=round(pkg_var, 1),
                          placement_date=datetime(2026, random.randint(1, 6), random.randint(1, 28)),
                          status="placed")
            placement_batch.append(p)
        db.add_all(placement_batch)
        db.flush()

        # ========== INFRASTRUCTURE ==========
        print("  🏢 Creating infrastructure...")

        # Classrooms
        classroom_data = [
            ("A101", 1, 60, 52), ("A102", 1, 60, 48), ("A103", 1, 60, 55),
            ("A104", 1, 60, 45), ("A105", 1, 40, 35), ("A106", 1, 40, 38),
            ("A201", 2, 60, 50), ("A202", 2, 60, 56), ("A203", 2, 60, 42),
            ("A204", 2, 60, 58), ("A205", 2, 40, 32), ("A206", 2, 40, 36),
            ("A301", 3, 80, 65), ("A302", 3, 80, 70), ("A303", 3, 60, 48),
            ("A304", 3, 60, 44), ("A305", 3, 120, 0),  # Seminar Hall
            ("A306", 3, 30, 24),  # Faculty Room
        ]
        classrooms = []
        for name, floor, cap, occ in classroom_data:
            room_type = "classroom"
            if "Seminar" in name or cap >= 120:
                room_type = "seminar_hall"
            if occ == 24 and cap == 30:
                room_type = "faculty_room"
            cr = Classroom(name=f"Classroom {name}" if room_type == "classroom" else
                           ("Seminar Hall" if room_type == "seminar_hall" else "Faculty Room"),
                           block="Block A", floor=floor, capacity=cap,
                           current_occupancy=occ, room_type=room_type, status="NORMAL")
            classrooms.append(cr)
        db.add_all(classrooms)
        db.flush()

        # Labs
        lab_data = [
            ("AI Lab 01", 1, 60, 52, "computer", 87.0, "NORMAL",
             datetime(2026, 8, 1), datetime(2026, 9, 15)),
            ("AI Lab 02", 1, 60, 48, "computer", 87.0, "ATTENTION",
             datetime(2026, 8, 10), datetime(2026, 8, 28)),
            ("ML Lab", 2, 50, 42, "computer", 78.0, "NORMAL",
             datetime(2026, 7, 20), datetime(2026, 9, 20)),
            ("Data Science Lab", 2, 40, 35, "computer", 82.0, "NORMAL",
             datetime(2026, 7, 15), datetime(2026, 9, 10)),
            ("Research Lab", 2, 20, 12, "research", 60.0, "NORMAL",
             datetime(2026, 6, 1), datetime(2026, 10, 1)),
        ]
        labs = []
        for name, floor, cap, occ, ltype, util, status, last_m, next_m in lab_data:
            lab = Lab(name=name, block="Block A", floor=floor, capacity=cap,
                      current_occupancy=occ, lab_type=ltype,
                      utilization_percent=util, status=status,
                      last_maintenance=last_m, next_maintenance=next_m)
            labs.append(lab)
        db.add_all(labs)
        db.flush()

        # Equipment
        equip_data = [
            # AI Lab 01
            (labs[0].id, "Desktop Computers", "computer", 60, 58, 2, 0, "NORMAL"),
            (labs[0].id, "GPU Workstations", "gpu", 10, 10, 0, 0, "NORMAL"),
            (labs[0].id, "Projector", "projector", 1, 1, 0, 0, "NORMAL"),
            (labs[0].id, "Switches", "network", 4, 4, 0, 0, "NORMAL"),
            # AI Lab 02 - has issues
            (labs[1].id, "Desktop Computers", "computer", 58, 54, 4, 0, "ATTENTION"),
            (labs[1].id, "GPU Workstations", "gpu", 8, 7, 1, 0, "ATTENTION"),
            (labs[1].id, "Projector", "projector", 1, 1, 0, 0, "NORMAL"),
            (labs[1].id, "UPS Systems", "power", 4, 3, 1, 0, "ATTENTION"),
            # ML Lab
            (labs[2].id, "Desktop Computers", "computer", 50, 48, 2, 0, "NORMAL"),
            (labs[2].id, "GPU Servers", "gpu", 4, 4, 0, 0, "NORMAL"),
            # Data Science Lab
            (labs[3].id, "Desktop Computers", "computer", 40, 39, 1, 0, "NORMAL"),
            (labs[3].id, "Data Servers", "server", 2, 2, 0, 0, "NORMAL"),
            # Research Lab
            (labs[4].id, "Workstations", "computer", 20, 19, 1, 0, "NORMAL"),
            (labs[4].id, "GPU Cluster", "gpu", 2, 2, 0, 0, "NORMAL"),
        ]
        equip_batch = []
        for lab_id, name, etype, total, working, faulty, maint, status in equip_data:
            eq = Equipment(lab_id=lab_id, name=name, equipment_type=etype,
                           total_quantity=total, working=working, faulty=faulty,
                           under_maintenance=maint, status=status,
                           last_maintenance=datetime(2026, 7, random.randint(1, 28)),
                           next_maintenance=datetime(2026, 9, random.randint(1, 28)))
            equip_batch.append(eq)
        db.add_all(equip_batch)
        db.flush()

        # Maintenance records
        maint_batch = [
            Maintenance(entity_type="lab", entity_id=labs[1].id,
                        title="AI Lab 02 - Computer Repairs", description="4 desktop computers reporting hardware failures. GPU workstation needs driver update.",
                        status="pending", priority="high", scheduled_date=datetime(2026, 8, 28)),
            Maintenance(entity_type="lab", entity_id=labs[1].id,
                        title="AI Lab 02 - UPS Replacement", description="1 UPS system showing battery degradation.",
                        status="pending", priority="medium", scheduled_date=datetime(2026, 9, 5)),
            Maintenance(entity_type="lab", entity_id=labs[2].id,
                        title="ML Lab - Routine Maintenance", description="Quarterly maintenance of all systems.",
                        status="in_progress", priority="low", scheduled_date=datetime(2026, 8, 25)),
        ]
        db.add_all(maint_batch)
        db.flush()

        # ========== EVENTS ==========
        print("  📅 Creating events...")
        events = [
            Event(title="Internal Exam 1", description="First internal examination for all courses",
                  event_type="exam", start_date=datetime(2026, 9, 1), end_date=datetime(2026, 9, 5),
                  location="All Classrooms"),
            Event(title="AI Workshop", description="Workshop on Generative AI and LLMs",
                  event_type="event", start_date=datetime(2026, 9, 10), location="Seminar Hall"),
            Event(title="Faculty Meeting", description="Monthly faculty meeting to discuss department progress",
                  event_type="meeting", start_date=datetime(2026, 8, 30), location="Faculty Room"),
            Event(title="Hackathon 2026", description="24-hour department hackathon",
                  event_type="event", start_date=datetime(2026, 9, 15), end_date=datetime(2026, 9, 16),
                  location="AI Lab 01 & 02"),
            Event(title="Assignment Deadline - ML", description="Machine Learning assignment 3 due",
                  event_type="deadline", start_date=datetime(2026, 8, 28)),
            Event(title="Mid Semester Exams", description="Mid semester examinations",
                  event_type="exam", start_date=datetime(2026, 10, 1), end_date=datetime(2026, 10, 7),
                  location="All Classrooms"),
        ]
        db.add_all(events)
        db.flush()

        # ========== ALERTS ==========
        print("  🔔 Creating alerts...")
        alerts = [
            Alert(alert_type="academic", severity="CRITICAL",
                  title="12 Students at High Risk",
                  description="12 students have risk scores above 70. Immediate mentor intervention recommended.",
                  related_entity_type="department", status="unread"),
            Alert(alert_type="infrastructure", severity="WARNING",
                  title="AI Lab 02 - Equipment Issues",
                  description="4 computers and 1 GPU workstation faulty in AI Lab 02. 1 UPS needs replacement.",
                  related_entity_type="lab", related_entity_id=labs[1].id, status="unread"),
            Alert(alert_type="attendance", severity="WARNING",
                  title="Section B Attendance Declining",
                  description="Average attendance in Section B has dropped from 84% to 76% over the last 2 weeks.",
                  related_entity_type="section", status="unread"),
            Alert(alert_type="academic", severity="INFO",
                  title="Internal Exam 1 Approaching",
                  description="First internal exams scheduled for September 1-5, 2026.",
                  related_entity_type="event", status="unread"),
            Alert(alert_type="infrastructure", severity="INFO",
                  title="ML Lab Routine Maintenance",
                  description="Quarterly maintenance in progress for ML Lab.",
                  related_entity_type="lab", related_entity_id=labs[2].id, status="read"),
            Alert(alert_type="academic", severity="SUCCESS",
                  title="Department Attendance Improved",
                  description="Overall department attendance improved by 6% compared to last month.",
                  related_entity_type="department", status="read"),
            Alert(alert_type="general", severity="WARNING",
                  title="Faculty Workload Imbalance",
                  description="3 faculty members have workload index above 90%. Consider redistribution.",
                  related_entity_type="faculty", status="unread"),
        ]
        db.add_all(alerts)
        db.flush()

        # ========== AI INSIGHTS ==========
        print("  🤖 Creating AI insights...")
        insights = [
            AIInsight(insight_type="risk", severity="CRITICAL",
                      title="12 students require immediate intervention",
                      description="Based on attendance, marks, and assignment completion analysis, 12 students are classified as high-risk.",
                      evidence="Average attendance: 58%, Average internal marks: 42%, Assignment completion: 45%",
                      prediction="Without intervention, these students have a 78% probability of failing at least one subject.",
                      recommendation="Begin mentor intervention program. Schedule individual counseling sessions within the next week."),
            AIInsight(insight_type="infrastructure", severity="WARNING",
                      title="AI Lab 02 requires maintenance attention",
                      description="Multiple equipment failures detected in AI Lab 02.",
                      evidence="4 faulty computers, 1 faulty GPU workstation, 1 degraded UPS",
                      prediction="If not addressed, lab utilization could drop to 70% within 2 weeks.",
                      recommendation="Schedule priority maintenance for AI Lab 02. Order replacement parts for UPS system."),
            AIInsight(insight_type="attendance", severity="WARNING",
                      title="Section B attendance declining steadily",
                      description="Section B has shown a consistent downward trend in attendance over 3 weeks.",
                      evidence="Week 1: 84%, Week 2: 80%, Week 3: 76%",
                      prediction="If the trend continues, Section B attendance could fall below 70% by next month.",
                      recommendation="Investigate root cause. Consider faculty engagement review for Section B courses."),
            AIInsight(insight_type="performance", severity="SUCCESS",
                      title="Department attendance improved by 6%",
                      description="Overall department attendance has shown positive improvement compared to last month.",
                      evidence="Previous month: 76%, Current month: 82%",
                      prediction="Positive trend likely to continue with current interventions.",
                      recommendation="Continue current attendance monitoring practices. Recognize high-attendance sections."),
            AIInsight(insight_type="engagement", severity="INFO",
                      title="Faculty workload distribution is uneven",
                      description="3 faculty members have workload indices above 90%, while 5 have indices below 50%.",
                      evidence="High workload: Dr. Anitha Rao (94%), Mr. Anil Kumar (92%), Ms. Kavya Nair (91%)",
                      prediction="Sustained high workload may affect teaching quality and faculty satisfaction.",
                      recommendation="Redistribute course assignments. Consider hiring additional lab instructors."),
        ]
        db.add_all(insights)
        db.flush()

        # ========== AI PREDICTIONS ==========
        print("  📊 Creating predictions...")
        predictions = [
            AIPrediction(prediction_type="student_risk", entity_type="student",
                         title="Student Risk Prediction - Current Semester",
                         description="Based on current academic data, 12 students are at high risk, 45 at medium risk.",
                         prediction_value=12.0, confidence=0.85, severity="CRITICAL",
                         evidence="Analysis of 642 students' attendance, marks, and assignments",
                         recommendation="Focus intervention on 12 high-risk students first"),
            AIPrediction(prediction_type="attendance_trend", entity_type="department",
                         title="Attendance Forecast - Next Month",
                         description="Department attendance predicted to stabilize at 80-82%",
                         prediction_value=81.0, confidence=0.78, severity="INFO",
                         evidence="6-week attendance trend analysis",
                         recommendation="Maintain current monitoring; watch Section B closely"),
            AIPrediction(prediction_type="maintenance", entity_type="lab",
                         title="Equipment Failure Risk",
                         description="AI Lab 02 has 35% probability of additional equipment failures in next 2 weeks",
                         prediction_value=35.0, confidence=0.72, severity="WARNING",
                         evidence="Equipment age and failure pattern analysis",
                         recommendation="Preemptive maintenance recommended"),
        ]
        db.add_all(predictions)
        db.flush()

        # ========== AI RECOMMENDATIONS ==========
        print("  💡 Creating recommendations...")
        recommendations = [
            AIRecommendation(recommendation_type="academic", title="Initiate Mentor Intervention Program",
                             description="Assign mentors to 12 high-risk students. Schedule weekly check-ins focusing on attendance and assignment completion.",
                             priority="high", target_role="HOD"),
            AIRecommendation(recommendation_type="infrastructure", title="Priority Maintenance for AI Lab 02",
                             description="Schedule immediate repair of 4 faulty computers and 1 UPS. Order replacement GPU workstation components.",
                             priority="high", target_role="ADMIN"),
            AIRecommendation(recommendation_type="academic", title="Attendance Improvement Drive for Section B",
                             description="Implement attendance improvement measures for Section B. Consider interactive teaching methods and student engagement activities.",
                             priority="medium", target_role="HOD"),
            AIRecommendation(recommendation_type="faculty", title="Redistribute Faculty Workload",
                             description="Redistribute 2-3 courses from high-workload faculty to those with lower workload indices.",
                             priority="medium", target_role="HOD"),
            AIRecommendation(recommendation_type="engagement", title="Organize Department Hackathon",
                             description="Organize a 24-hour hackathon to boost student engagement and practical skills development.",
                             priority="low", target_role="HOD"),
        ]
        db.add_all(recommendations)
        db.flush()

        # ========== PROFILES ==========
        print("  👤 Creating professional profiles...")

        # Rahul Kumar - detailed demo profile
        rahul_profile = UserProfile(
            user_id=student_user.id,
            bio="AI & ML enthusiast passionate about solving real-world problems with machine learning. Currently exploring deep learning and NLP. Looking for opportunities to apply my skills in innovative projects.",
            career_interests="Machine Learning Engineer, Data Scientist, AI Researcher",
        )
        db.add(rahul_profile)
        db.flush()

        # Rahul's skills
        rahul_skills = [Skill(profile_id=rahul_profile.id, skill_name=s)
                        for s in ["Python", "React", "Machine Learning", "SQL", "Git", "TensorFlow", "Pandas", "NumPy"]]
        db.add_all(rahul_skills)

        # Rahul's links
        rahul_links = [
            ProfileLink(profile_id=rahul_profile.id, platform="LinkedIn", url="https://linkedin.com/in/rahulkumar-demo"),
            ProfileLink(profile_id=rahul_profile.id, platform="GitHub", url="https://github.com/rahulkumar-demo"),
            ProfileLink(profile_id=rahul_profile.id, platform="Portfolio", url="https://rahulkumar-demo.dev"),
        ]
        db.add_all(rahul_links)

        # Rahul's certificates
        rahul_certs = [
            Certificate(profile_id=rahul_profile.id, title="Machine Learning Specialization",
                        issuer="Coursera - Stanford", issue_date=datetime(2026, 3, 15),
                        credential_id="ML-CERT-2026-001",
                        credential_url="https://coursera.org/verify/demo-ml-cert",
                        description="Comprehensive ML course covering supervised and unsupervised learning, neural networks, and practical applications.",
                        verification_status="Self Added", related_skills="Machine Learning, Python"),
            Certificate(profile_id=rahul_profile.id, title="Python for Data Science",
                        issuer="IBM", issue_date=datetime(2026, 1, 20),
                        credential_id="PY-DS-2026-042",
                        description="Python programming for data analysis, visualization, and machine learning.",
                        verification_status="Self Added", related_skills="Python, Data Science, Pandas"),
            Certificate(profile_id=rahul_profile.id, title="AWS Cloud Practitioner",
                        issuer="Amazon Web Services", issue_date=datetime(2025, 11, 10),
                        credential_id="AWS-CP-2025-789",
                        description="Foundational cloud computing concepts and AWS services.",
                        verification_status="Self Added", related_skills="AWS, Cloud Computing"),
        ]
        db.add_all(rahul_certs)

        # Rahul's projects
        rahul_projects = [
            ProfileProject(profile_id=rahul_profile.id, name="Sentiment Analysis Dashboard",
                           description="Real-time sentiment analysis of social media data using NLP and machine learning. Built with Python, Flask, and React.",
                           technologies="Python, Flask, React, NLTK, scikit-learn",
                           role="Lead Developer", project_date=datetime(2026, 5, 1),
                           github_url="https://github.com/rahulkumar-demo/sentiment-dashboard"),
            ProfileProject(profile_id=rahul_profile.id, name="Smart Attendance System",
                           description="Face recognition-based attendance system using OpenCV and deep learning.",
                           technologies="Python, OpenCV, TensorFlow, Flask",
                           role="Developer", project_date=datetime(2026, 2, 15),
                           github_url="https://github.com/rahulkumar-demo/smart-attendance"),
        ]
        db.add_all(rahul_projects)

        # Create profiles for other demo students
        demo_students_profiles = [
            ("Priya Sharma", "Passionate about AI and its applications in healthcare. Research interests in medical image analysis.",
             ["Python", "TensorFlow", "Computer Vision", "OpenCV", "R", "MATLAB"],
             "https://linkedin.com/in/priyasharma-demo", "https://github.com/priyasharma-demo"),
            ("Arjun Reddy", "Full-stack developer and ML enthusiast. Love building products that solve real problems.",
             ["JavaScript", "React", "Node.js", "Python", "MongoDB", "Docker", "AWS"],
             "https://linkedin.com/in/arjunreddy-demo", "https://github.com/arjunreddy-demo"),
            ("Sneha Patel", "Data science enthusiast with a focus on NLP and text analytics.",
             ["Python", "NLP", "Pandas", "scikit-learn", "SQL", "Power BI"],
             "https://linkedin.com/in/snehapatel-demo", "https://github.com/snehapatel-demo"),
            ("Kiran Kumar", "Aspiring ML engineer interested in reinforcement learning and robotics.",
             ["Python", "PyTorch", "C++", "ROS", "Linux", "Git"],
             "https://linkedin.com/in/kirankumar-demo", "https://github.com/kirankumar-demo"),
        ]

        # Find or create users for these profiles
        for idx, (name, bio, skills, linkedin, github) in enumerate(demo_students_profiles):
            # These are among our created students
            if idx + 1 < len(student_users_list):
                su = student_users_list[idx + 1]
            else:
                continue

            profile = UserProfile(user_id=su.id, bio=bio)
            db.add(profile)
            db.flush()

            for sk in skills:
                db.add(Skill(profile_id=profile.id, skill_name=sk))
            db.add(ProfileLink(profile_id=profile.id, platform="LinkedIn", url=linkedin))
            db.add(ProfileLink(profile_id=profile.id, platform="GitHub", url=github))

            # Add a random certificate
            cert_data = random.choice(CERT_TITLES)
            db.add(Certificate(profile_id=profile.id, title=cert_data[0],
                               issuer=cert_data[1], issue_date=datetime(2026, random.randint(1, 7), 15),
                               verification_status="Self Added",
                               related_skills=", ".join(cert_data[2])))

        # Faculty profiles
        hod_profile = UserProfile(
            user_id=hod_user.id,
            bio="Professor and Head of Department with 22+ years of experience in AI and Machine Learning. Published 50+ research papers in international journals.",
            qualifications="Ph.D. in Computer Science, M.Tech in AI",
            areas_of_expertise="Artificial Intelligence, Machine Learning, Deep Learning, Neural Networks",
        )
        db.add(hod_profile)
        db.flush()

        for sk in ["Artificial Intelligence", "Machine Learning", "Deep Learning", "Python", "TensorFlow", "Research"]:
            db.add(Skill(profile_id=hod_profile.id, skill_name=sk))
        db.add(ProfileLink(profile_id=hod_profile.id, platform="LinkedIn", url="https://linkedin.com/in/drrajeshsharma-demo"))
        db.add(ProfileLink(profile_id=hod_profile.id, platform="GitHub", url="https://github.com/drrajeshsharma-demo"))

        faculty_profile = UserProfile(
            user_id=faculty_user.id,
            bio="Associate Professor specializing in Deep Learning and Neural Networks. Passionate about bridging the gap between research and industry applications.",
            qualifications="Ph.D. in Deep Learning, M.Tech in Computer Science",
            areas_of_expertise="Deep Learning, Neural Networks, Computer Vision",
        )
        db.add(faculty_profile)
        db.flush()

        for sk in ["Deep Learning", "PyTorch", "Computer Vision", "Python", "Research", "Neural Networks"]:
            db.add(Skill(profile_id=faculty_profile.id, skill_name=sk))
        db.add(ProfileLink(profile_id=faculty_profile.id, platform="LinkedIn", url="https://linkedin.com/in/dranitharao-demo"))

        db.commit()
        print("✅ Database seeded successfully!")
        print(f"   📊 Students: {len(student_records)}")
        print(f"   👨‍🏫 Faculty: {len(faculty_records)}")
        print(f"   📚 Courses: {len(course_records)}")
        print(f"   🏢 Labs: {len(labs)}")
        print(f"   🏫 Classrooms: {len(classrooms)}")
        print(f"   🔔 Alerts: {len(alerts)}")
        print(f"   🤖 AI Insights: {len(insights)}")

    except Exception as e:
        db.rollback()
        print(f"❌ Error seeding database: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
