from fastapi import APIRouter
from app.api.v1.endpoints import users, organizations, integrations, controls, evidence, reports, dashboard

api_router = APIRouter()

api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(organizations.router, prefix="/organizations", tags=["organizations"])
api_router.include_router(integrations.router, prefix="/integrations", tags=["integrations"])
api_router.include_router(controls.router, prefix="/controls", tags=["controls"])
api_router.include_router(evidence.router, prefix="/evidence", tags=["evidence"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
