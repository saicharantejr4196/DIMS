import pytest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, SessionLocal
from app.seed import seed_database

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
def setup_db():
    seed_database()

def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["institution"] == "Vaagdevi College of Engineering"
    assert data["department"] == "CSE (AI & ML)"

def test_hod_login_success():
    response = client.post("/auth/login", json={
        "email": "hod@college.demo",
        "password": "Demo@123"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["user"]["role"] == "HOD"

def test_invalid_login():
    response = client.post("/auth/login", json={
        "email": "hod@college.demo",
        "password": "WrongPassword"
    })
    assert response.status_code == 401

def test_dashboard_authenticated():
    login_res = client.post("/auth/login", json={"email": "hod@college.demo", "password": "Demo@123"})
    token = login_res.json()["access_token"]
    
    response = client.get("/dashboard", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    assert "health" in data
    assert "kpis" in data
    assert data["health"]["overall"] > 0

def test_student_cannot_access_hod_api():
    # Login as student
    student_res = client.post("/auth/login", json={"email": "student@college.demo", "password": "Demo@123"})
    student_token = student_res.json()["access_token"]

    # Student trying to call HOD search endpoint -> MUST BE 403
    response = client.get("/hod/students/search?q=Rahul", headers={"Authorization": f"Bearer {student_token}"})
    assert response.status_code == 403

def test_hod_can_access_hod_api():
    hod_res = client.post("/auth/login", json={"email": "hod@college.demo", "password": "Demo@123"})
    hod_token = hod_res.json()["access_token"]

    response = client.get("/hod/students/search?q=Rahul", headers={"Authorization": f"Bearer {hod_token}"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert any("Rahul" in s["name"] for s in data)

def test_twin_ai_chat():
    hod_res = client.post("/auth/login", json={"email": "hod@college.demo", "password": "Demo@123"})
    hod_token = hod_res.json()["access_token"]

    response = client.post("/ai/chat", json={"message": "What is Rahul Kumar's LinkedIn URL?"}, headers={"Authorization": f"Bearer {hod_token}"})
    assert response.status_code == 200
    assert "linkedin" in response.json()["response"].lower()
