from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.integration import Integration
from app.schemas.integration import IntegrationCreate, IntegrationResponse

router = APIRouter()


@router.get("/", response_model=List[IntegrationResponse])
async def get_integrations(
    organization_id: int = None,
    db: Session = Depends(get_db)
):
    query = db.query(Integration)
    if organization_id:
        query = query.filter(Integration.organization_id == organization_id)
    return query.all()


@router.post("/", response_model=IntegrationResponse)
async def create_integration(integration: IntegrationCreate, db: Session = Depends(get_db)):
    db_integration = Integration(**integration.dict())
    db.add(db_integration)
    db.commit()
    db.refresh(db_integration)
    return db_integration


@router.get("/{integration_id}", response_model=IntegrationResponse)
async def get_integration(integration_id: int, db: Session = Depends(get_db)):
    integration = db.query(Integration).filter(Integration.id == integration_id).first()
    if not integration:
        raise HTTPException(status_code=404, detail="Integration not found")
    return integration


@router.post("/{integration_id}/sync")
async def sync_integration(integration_id: int, db: Session = Depends(get_db)):
    integration = db.query(Integration).filter(Integration.id == integration_id).first()
    if not integration:
        raise HTTPException(status_code=404, detail="Integration not found")
    
    # TODO: Implement actual sync logic based on integration type
    integration.sync_status = "pending"
    db.commit()
    
    return {"message": "Sync started", "integration_id": integration_id}
