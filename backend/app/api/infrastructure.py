from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.auth import get_current_user
from app.models.user import User
from app.models.infrastructure import Classroom, Lab, Equipment, Maintenance

router = APIRouter(prefix="/infrastructure", tags=["Infrastructure"])

@router.get("")
def get_infrastructure_overview(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    classrooms = db.query(Classroom).all()
    labs = db.query(Lab).all()
    equipments = db.query(Equipment).all()
    maintenances = db.query(Maintenance).all()

    total_capacity = sum(c.capacity for c in classrooms) + sum(l.capacity for l in labs)
    total_occupancy = sum(c.current_occupancy for c in classrooms) + sum(l.current_occupancy for l in labs)
    total_equip = sum(e.total_quantity for e in equipments)
    faulty_equip = sum(e.faulty for e in equipments)

    return {
        "summary": {
            "total_classrooms": len(classrooms),
            "total_labs": len(labs),
            "total_capacity": total_capacity,
            "current_occupancy": total_occupancy,
            "overall_occupancy_rate": round((total_occupancy / max(total_capacity, 1)) * 100, 1),
            "total_equipment": total_equip,
            "faulty_equipment": faulty_equip,
            "pending_maintenance": len([m for m in maintenances if m.status == "pending"])
        },
        "labs": [{
            "id": l.id,
            "name": l.name,
            "block": l.block,
            "floor": l.floor,
            "capacity": l.capacity,
            "current_occupancy": l.current_occupancy,
            "lab_type": l.lab_type,
            "utilization_percent": l.utilization_percent,
            "status": l.status,
            "last_maintenance": str(l.last_maintenance.date()) if l.last_maintenance else None,
            "next_maintenance": str(l.next_maintenance.date()) if l.next_maintenance else None,
            "equipment_summary": {
                "total": sum(e.total_quantity for e in l.equipment),
                "working": sum(e.working for e in l.equipment),
                "faulty": sum(e.faulty for e in l.equipment)
            }
        } for l in labs],
        "classrooms": [{
            "id": c.id,
            "name": c.name,
            "block": c.block,
            "floor": c.floor,
            "capacity": c.capacity,
            "current_occupancy": c.current_occupancy,
            "room_type": c.room_type,
            "status": c.status,
            "has_projector": c.has_projector,
            "has_ac": c.has_ac,
            "has_wifi": c.has_wifi
        } for c in classrooms],
        "maintenances": [{
            "id": m.id,
            "entity_type": m.entity_type,
            "entity_id": m.entity_id,
            "title": m.title,
            "description": m.description,
            "status": m.status,
            "priority": m.priority,
            "scheduled_date": str(m.scheduled_date.date()) if m.scheduled_date else None
        } for m in maintenances]
    }

@router.get("/labs/{lab_id}")
def get_lab_detail(lab_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="Lab not found")
    
    equipments = db.query(Equipment).filter(Equipment.lab_id == lab.id).all()
    maintenances = db.query(Maintenance).filter(Maintenance.entity_type == "lab", Maintenance.entity_id == lab.id).all()

    return {
        "id": lab.id,
        "name": lab.name,
        "block": lab.block,
        "floor": lab.floor,
        "capacity": lab.capacity,
        "current_occupancy": lab.current_occupancy,
        "lab_type": lab.lab_type,
        "utilization_percent": lab.utilization_percent,
        "status": lab.status,
        "last_maintenance": str(lab.last_maintenance.date()) if lab.last_maintenance else "2026-08-10",
        "next_maintenance": str(lab.next_maintenance.date()) if lab.next_maintenance else "2026-08-28",
        "equipment": [{
            "id": e.id,
            "name": e.name,
            "type": e.equipment_type,
            "total": e.total_quantity,
            "working": e.working,
            "faulty": e.faulty,
            "under_maintenance": e.under_maintenance,
            "status": e.status
        } for e in equipments],
        "maintenances": [{
            "id": m.id,
            "title": m.title,
            "description": m.description,
            "status": m.status,
            "priority": m.priority,
            "scheduled_date": str(m.scheduled_date.date()) if m.scheduled_date else None
        } for m in maintenances]
    }
