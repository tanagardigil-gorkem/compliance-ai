from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.control import Control, ControlCategory, ControlStatus
from app.schemas.control import ControlCreate, ControlResponse, ControlUpdate

router = APIRouter()


@router.get("/", response_model=List[ControlResponse])
async def get_controls(
    category: ControlCategory = None,
    status: ControlStatus = None,
    db: Session = Depends(get_db)
):
    query = db.query(Control)
    
    if category:
        query = query.filter(Control.category == category)
    if status:
        query = query.filter(Control.status == status)
    
    return query.all()


@router.post("/", response_model=ControlResponse)
async def create_control(control: ControlCreate, db: Session = Depends(get_db)):
    db_control = Control(**control.dict())
    db.add(db_control)
    db.commit()
    db.refresh(db_control)
    return db_control


@router.get("/{control_id}", response_model=ControlResponse)
async def get_control(control_id: int, db: Session = Depends(get_db)):
    control = db.query(Control).filter(Control.id == control_id).first()
    if not control:
        raise HTTPException(status_code=404, detail="Control not found")
    return control


@router.put("/{control_id}", response_model=ControlResponse)
async def update_control(
    control_id: int, 
    control_update: ControlUpdate, 
    db: Session = Depends(get_db)
):
    control = db.query(Control).filter(Control.id == control_id).first()
    if not control:
        raise HTTPException(status_code=404, detail="Control not found")
    
    for field, value in control_update.dict(exclude_unset=True).items():
        setattr(control, field, value)
    
    db.commit()
    db.refresh(control)
    return control


@router.delete("/{control_id}")
async def delete_control(control_id: int, db: Session = Depends(get_db)):
    control = db.query(Control).filter(Control.id == control_id).first()
    if not control:
        raise HTTPException(status_code=404, detail="Control not found")
    
    db.delete(control)
    db.commit()
    return {"message": "Control deleted successfully"}
