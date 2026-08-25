from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models.user import User
from app.auth.auth import hash_password, verify_password, create_access_token, get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

class LoginRequest(BaseModel):
    email: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict

class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: str

@router.post("/login", response_model=LoginResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email).first()
    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=401, detail="Account is inactive")

    token = create_access_token({"sub": str(user.id), "role": user.role})

    return LoginResponse(
        access_token=token,
        user={"id": user.id, "email": user.email, "full_name": user.full_name, "role": user.role}
    )

@router.post("/logout")
def logout():
    return {"message": "Logged out successfully"}

@router.get("/me")
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    result = {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role,
    }
    if current_user.student:
        result["student"] = {
            "id": current_user.student.id,
            "roll_number": current_user.student.roll_number,
            "department": current_user.student.department,
            "year": current_user.student.year,
            "section": current_user.student.section,
            "cgpa": current_user.student.cgpa,
        }
    if current_user.faculty:
        result["faculty"] = {
            "id": current_user.faculty.id,
            "employee_id": current_user.faculty.employee_id,
            "department": current_user.faculty.department,
            "designation": current_user.faculty.designation,
        }
    if current_user.profile:
        result["profile_picture_url"] = current_user.profile.profile_picture_url
    return result
