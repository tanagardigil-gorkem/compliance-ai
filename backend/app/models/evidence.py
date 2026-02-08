from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Evidence(Base):
    __tablename__ = "evidence"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    evidence_type = Column(String, nullable=False)  # api_response, screenshot, document
    raw_data = Column(JSON)  # Original API response or file content
    processed_data = Column(JSON)  # Structured evidence data
    file_path = Column(String)  # S3 path for files
    is_compliant = Column(Boolean)
    compliance_score = Column(Integer)  # 0-100
    collected_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True))
    is_archived = Column(Boolean, default=False)
    
    # Relationships
    control_id = Column(Integer, ForeignKey("controls.id"))
    control = relationship("Control", back_populates="evidence")
    
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    organization = relationship("Organization", back_populates="evidence")
    
    integration_id = Column(Integer, ForeignKey("integrations.id"))
    integration = relationship("Integration", back_populates="evidence")
