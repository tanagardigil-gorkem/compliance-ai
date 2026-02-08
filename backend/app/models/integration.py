from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Integration(Base):
    __tablename__ = "integrations"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)  # github, google_workspace, aws, snyk
    display_name = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_configured = Column(Boolean, default=False)
    configuration = Column(JSON)  # encrypted config
    last_sync_at = Column(DateTime(timezone=True))
    sync_status = Column(String, default="pending")  # pending, success, error
    sync_error = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    organization = relationship("Organization", back_populates="integrations")
    evidence = relationship("Evidence", back_populates="integration")
