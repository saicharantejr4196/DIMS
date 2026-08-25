from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from pydantic import BaseModel, HttpUrl
from typing import List, Optional
from datetime import datetime
import os
import shutil
import uuid
from app.database import get_db
from app.auth.auth import get_current_user
from app.models.user import User, UserProfile, ProfileLink, Skill, Certificate, ProfileProject
from app.config import settings

router = APIRouter(prefix="/profile", tags=["Profile"])

class ProfileUpdateRequest(BaseModel):
    bio: Optional[str] = None
    career_interests: Optional[str] = None
    qualifications: Optional[str] = None
    areas_of_expertise: Optional[str] = None

class SkillCreate(BaseModel):
    skill_name: str

class LinkCreate(BaseModel):
    platform: str
    url: str

class CertificateCreate(BaseModel):
    title: str
    issuer: Optional[str] = None
    issue_date: Optional[str] = None
    expiry_date: Optional[str] = None
    credential_id: Optional[str] = None
    credential_url: Optional[str] = None
    description: Optional[str] = None
    related_skills: Optional[str] = None

class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    technologies: Optional[str] = None
    role: Optional[str] = None
    project_date: Optional[str] = None
    github_url: Optional[str] = None
    demo_url: Optional[str] = None

def get_or_create_profile(user: User, db: Session) -> UserProfile:
    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
    if not profile:
        profile = UserProfile(user_id=user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile

@router.get("")
def get_my_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_or_create_profile(current_user, db)
    
    # Fetch links, skills, certificates, projects
    links = db.query(ProfileLink).filter(ProfileLink.profile_id == profile.id).all()
    skills = db.query(Skill).filter(Skill.profile_id == profile.id).all()
    certs = db.query(Certificate).filter(Certificate.profile_id == profile.id).all()
    projects = db.query(ProfileProject).filter(ProfileProject.profile_id == profile.id).all()

    data = {
        "id": profile.id,
        "user_id": current_user.id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "role": current_user.role,
        "profile_picture_url": profile.profile_picture_url,
        "bio": profile.bio,
        "career_interests": profile.career_interests,
        "qualifications": profile.qualifications,
        "areas_of_expertise": profile.areas_of_expertise,
        "skills": [{"id": s.id, "skill_name": s.skill_name} for s in skills],
        "links": [{"id": l.id, "platform": l.platform, "url": l.url} for l in links],
        "certificates": [{
            "id": c.id,
            "title": c.title,
            "issuer": c.issuer,
            "issue_date": str(c.issue_date.date()) if c.issue_date else None,
            "expiry_date": str(c.expiry_date.date()) if c.expiry_date else None,
            "credential_id": c.credential_id,
            "credential_url": c.credential_url,
            "certificate_file_url": c.certificate_file_url,
            "description": c.description,
            "verification_status": c.verification_status,
            "related_skills": c.related_skills
        } for c in certs],
        "projects": [{
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "technologies": p.technologies,
            "role": p.role,
            "project_date": str(p.project_date.date()) if p.project_date else None,
            "github_url": p.github_url,
            "demo_url": p.demo_url,
            "image_url": p.image_url
        } for p in projects]
    }

    # Include institution controlled fields
    if current_user.student:
        data["institution_data"] = {
            "roll_number": current_user.student.roll_number,
            "department": current_user.student.department,
            "year": current_user.student.year,
            "section": current_user.student.section,
            "cgpa": current_user.student.cgpa,
            "semester": current_user.student.semester
        }
    elif current_user.faculty:
        data["institution_data"] = {
            "employee_id": current_user.faculty.employee_id,
            "department": current_user.faculty.department,
            "designation": current_user.faculty.designation,
            "specialization": current_user.faculty.specialization,
            "experience_years": current_user.faculty.experience_years
        }

    return data

@router.put("")
def update_profile(
    body: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_or_create_profile(current_user, db)
    if body.bio is not None:
        profile.bio = body.bio
    if body.career_interests is not None:
        profile.career_interests = body.career_interests
    if body.qualifications is not None:
        profile.qualifications = body.qualifications
    if body.areas_of_expertise is not None:
        profile.areas_of_expertise = body.areas_of_expertise
    
    db.commit()
    db.refresh(profile)
    return {"message": "Profile updated successfully"}

# Photo upload
@router.post("/photo")
async def upload_profile_photo(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    allowed = ["image/jpeg", "image/png", "image/webp", "image/jpg"]
    if file.content_type not in allowed:
        raise HTTPException(status_code=400, detail="Invalid image type. Supported: JPG, PNG, WEBP")
    
    ext = file.filename.split(".")[-1] if "." in file.filename else "png"
    filename = f"profile_{current_user.id}_{uuid.uuid4().hex[:8]}.{ext}"
    filepath = os.path.join(settings.UPLOAD_DIR, "profiles", filename)
    
    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    profile = get_or_create_profile(current_user, db)
    profile.profile_picture_url = f"/uploads/profiles/{filename}"
    db.commit()

    return {"message": "Profile picture updated", "url": profile.profile_picture_url}

@router.delete("/photo")
def delete_profile_photo(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_or_create_profile(current_user, db)
    profile.profile_picture_url = None
    db.commit()
    return {"message": "Profile photo removed"}

# Skills CRUD
@router.get("/skills")
def get_skills(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_or_create_profile(current_user, db)
    skills = db.query(Skill).filter(Skill.profile_id == profile.id).all()
    return [{"id": s.id, "skill_name": s.skill_name} for s in skills]

@router.post("/skills")
def add_skill(skill_in: SkillCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_or_create_profile(current_user, db)
    skill = Skill(profile_id=profile.id, skill_name=skill_in.skill_name.strip())
    db.add(skill)
    db.commit()
    db.refresh(skill)
    return {"id": skill.id, "skill_name": skill.skill_name}

@router.delete("/skills/{skill_id}")
def delete_skill(skill_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_or_create_profile(current_user, db)
    skill = db.query(Skill).filter(Skill.id == skill_id, Skill.profile_id == profile.id).first()
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found or access denied")
    db.delete(skill)
    db.commit()
    return {"message": "Skill deleted"}

# Links CRUD
@router.post("/links")
def add_link(link_in: LinkCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_or_create_profile(current_user, db)
    link = ProfileLink(profile_id=profile.id, platform=link_in.platform, url=link_in.url)
    db.add(link)
    db.commit()
    db.refresh(link)
    return {"id": link.id, "platform": link.platform, "url": link.url}

@router.delete("/links/{link_id}")
def delete_link(link_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_or_create_profile(current_user, db)
    link = db.query(ProfileLink).filter(ProfileLink.id == link_id, ProfileLink.profile_id == profile.id).first()
    if not link:
        raise HTTPException(status_code=404, detail="Link not found or access denied")
    db.delete(link)
    db.commit()
    return {"message": "Link deleted"}

# Certificates CRUD & Upload
@router.post("/certificates")
def add_certificate(
    cert_in: CertificateCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_or_create_profile(current_user, db)
    issue_d = None
    if cert_in.issue_date:
        try:
            issue_d = datetime.strptime(cert_in.issue_date, "%Y-%m-%d")
        except:
            pass

    cert = Certificate(
        profile_id=profile.id,
        title=cert_in.title,
        issuer=cert_in.issuer,
        issue_date=issue_d,
        credential_id=cert_in.credential_id,
        credential_url=cert_in.credential_url,
        description=cert_in.description,
        related_skills=cert_in.related_skills,
        verification_status="Self Added"
    )
    db.add(cert)
    db.commit()
    db.refresh(cert)
    return {"id": cert.id, "title": cert.title, "message": "Certificate added"}

@router.delete("/certificates/{cert_id}")
def delete_certificate(cert_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_or_create_profile(current_user, db)
    cert = db.query(Certificate).filter(Certificate.id == cert_id, Certificate.profile_id == profile.id).first()
    if not cert:
        raise HTTPException(status_code=404, detail="Certificate not found or access denied")
    db.delete(cert)
    db.commit()
    return {"message": "Certificate deleted"}

# Projects CRUD
@router.post("/projects")
def add_project(
    proj_in: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_or_create_profile(current_user, db)
    proj_d = None
    if proj_in.project_date:
        try:
            proj_d = datetime.strptime(proj_in.project_date, "%Y-%m-%d")
        except:
            pass

    project = ProfileProject(
        profile_id=profile.id,
        name=proj_in.name,
        description=proj_in.description,
        technologies=proj_in.technologies,
        role=proj_in.role,
        project_date=proj_d,
        github_url=proj_in.github_url,
        demo_url=proj_in.demo_url
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return {"id": project.id, "name": project.name, "message": "Project added"}

@router.delete("/projects/{proj_id}")
def delete_project(proj_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_or_create_profile(current_user, db)
    proj = db.query(ProfileProject).filter(ProfileProject.id == proj_id, ProfileProject.profile_id == profile.id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found or access denied")
    db.delete(proj)
    db.commit()
    return {"message": "Project deleted"}
