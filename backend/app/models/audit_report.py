from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class AuditReport(Base):
    __tablename__ = "audit_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    framework = Column(String, nullable=False)  # soc2, iso27001
    report_type = Column(String, default="comprehensive")  # comprehensive, summary
    status = Column(String, default="generating")  # generating, completed, failed
    file_path = Column(String)  # S3 path for PDF
    json_data = Column(JSON)  # Full report data in JSON format
    compliance_score = Column(Integer)  # Overall score 0-100
    control_count = Column(Integer)
    passed_controls = Column(Integer)
    failed_controls = Column(Integer)
    generated_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True))
    
    # Relationships
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    organization = relationship("Organization", back_populates="audit_reports")
