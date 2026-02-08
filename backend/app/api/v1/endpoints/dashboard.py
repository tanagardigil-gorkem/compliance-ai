from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.compliance_scoring import ComplianceScoringService

router = APIRouter()


@router.get("/score/{organization_id}")
async def get_compliance_score(organization_id: int, db: Session = Depends(get_db)):
    scoring_service = ComplianceScoringService(db)
    return scoring_service.calculate_overall_score(organization_id)


@router.get("/control/{control_id}")
async def get_control_detail(
    control_id: int,
    organization_id: int,
    db: Session = Depends(get_db)
):
    scoring_service = ComplianceScoringService(db)
    detail = scoring_service.get_control_details(control_id, organization_id)
    if not detail:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Control not found")
    return detail
