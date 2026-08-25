# DEPARTMENT DIGITAL TWIN — CSE (AI & ML)
### Vaagdevi College of Engineering

> **See Your Department. Understand Its Health. Predict Its Future. Take Action.**

---

## 1. Overview

**Department Digital Twin** is an intelligent digital representation of the **CSE (AI & ML)** department at **Vaagdevi College of Engineering**. It bridges operational telemetry, academic analytics, multi-factor student risk prediction, infrastructure monitoring, and professional identity into a single responsive, AI-augmented Command Center.

---

## 2. Key Features

- 👑 **HOD Command Center**: Live Department Health Score (with transparent 6-factor weighting breakdown), 8 KPI metric cards, performance trends, student risk matrix, critical alerts, and AI insights.
- 🏢 **Interactive Digital Twin (Block A)**: Real-time 2.5D / 3D telemetry of classrooms, AI Labs, GPU workstations, computer fault diagnostics, room occupancy, utilization %, and emergency maintenance scheduling.
- 🎓 **Student Intelligence & Risk Engine**: Multi-factor weighted heuristic risk calculation (Attendance 30%, Internal Marks 25%, Assignments 15%, CGPA 15%, Subject Performance 15%), explainable diagnostic factors ("Why is this student at risk?"), and prescriptive intervention steps.
- 👨‍🏫 **Faculty Analytics**: Workload index calculation, teaching hours distribution, and course assignments.
- 🤖 **TwinAI Department Assistant**: Natural language conversational interface with intent detection, diagnostic reasoning, and **strict backend-enforced HOD-only professional profile lookups** (e.g. *"What is Rahul Kumar's LinkedIn URL?"*).
- 👤 **Professional Profile Identity**: Rich student/faculty profiles with bio, skills, professional links (LinkedIn, GitHub, Portfolio), self-added certificates, and showcase projects.
- 📊 **Audit-Ready Report Generation**: One-click daily and monthly department audit reports ready for printing and saving as PDF.

---

## 3. Tech Stack

- **Backend**: Python 3.12, FastAPI, SQLAlchemy ORM, Pydantic, SQLite (zero-setup, PostgreSQL ready)
- **Frontend**: Modern SPA with Glassmorphism, Tailwind CSS Design System, Lucide Icons, Chart.js
- **Auth & Security**: JWT tokens, bcrypt password hashing, strict backend-level Role-Based Access Control (RBAC)
- **AI Engine**: Provider-agnostic architecture with deterministic fallback (works 100% offline without API keys)

---

## 4. Demo Credentials

| Role | Email | Password | Access Level |
|---|---|---|---|
| **HOD** | `hod@college.demo` | `Demo@123` | Full access + HOD TwinAI Intelligence |
| **Faculty** | `faculty@college.demo` | `Demo@123` | Faculty Workload, Student lists, My Profile |
| **Student** | `student@college.demo` | `Demo@123` | Rahul Kumar's Profile, Academics, Digital Twin |
| **Management** | `management@college.demo` | `Demo@123` | High-level analytics & Reports |
| **Admin** | `admin@college.demo` | `Demo@123` | Operational management |

*Note: The login screen also features **1-Click Quick Demo Login Buttons** for rapid judge and presentation evaluation!*

---

## 5. Quick Start Instructions

### 1. Install Dependencies
```bash
# In the root or backend directory:
py -3 -m pip install -r backend/requirements.txt
```

### 2. Seed Database
```bash
cd backend
py -3 -m app.seed
```
*Seeds 642 students, 28 faculty, 42 courses, 5 labs, 18 classrooms, alerts, AI insights, and detailed demo profiles (including Rahul Kumar `22A61A6701`).*

### 3. Run Application Server
```bash
cd backend
py -3 -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
Open your browser and navigate to:
👉 **`http://127.0.0.1:8000`**

### 4. Run Automated Tests
```bash
cd backend
py -3 -m pytest tests/ -v
```

---

## 6. Demo Presentation Flow

1. **Login as HOD**: Use 1-Click "👑 HOD Login" or `hod@college.demo`.
2. **Command Center**: View the Department Health Score (84%), click *"How is Health Calculated?"* to show the 6-component weighted formula modal.
3. **Critical Alerts**: Review the 12 High-Risk Students alert and AI Lab 02 Faulty Computers warning.
4. **Digital Twin**: Navigate to *Digital Twin*, click **AI Lab 02** to reveal 4 faulty PCs and schedule priority maintenance.
5. **Student Intelligence**: Filter by *High Risk (12)*, open **Rahul Kumar (22A61A6701)** to review why he is at risk and recommended mentor interventions.
6. **TwinAI Assistant**: 
   - Ask: *"What is Rahul Kumar's LinkedIn URL?"* (Authorized HOD response returns LinkedIn link and certificates).
   - Ask: *"What are the biggest problems in my department?"*
   - Ask: *"What should we do?"*
7. **Report Generator**: Navigate to *Reports*, click *Generate Monthly Report*, and view the audit summary.

---

## 7. Security Enforcement

All HOD-only capabilities are strictly guarded at the backend router level (`backend/app/auth/auth.py` via `require_hod` dependency). Non-HOD roles calling `/hod/*` or attempting cross-student lookups receive an **HTTP 403 Forbidden**.
