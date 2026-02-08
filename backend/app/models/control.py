from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class ControlCategory(str, enum.Enum):
    ACCESS_CONTROL = "access_control"
    CHANGE_MANAGEMENT = "change_management"
    VULNERABILITY_MANAGEMENT = "vulnerability_management"
    INFRASTRUCTURE_SECURITY = "infrastructure_security"


class ControlStatus(str, enum.Enum):
    PASS = "pass"
    FAIL = "fail"
    UNKNOWN = "unknown"


class Control(Base):
    __tablename__ = "controls"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    category = Column(Enum(ControlCategory), nullable=False)
    framework = Column(String, default="soc2")  # soc2, iso27001
    control_id = Column(String, nullable=False)  # e.g., "AC-1", "CM-2"
    status = Column(Enum(ControlStatus), default=ControlStatus.UNKNOWN)
    last_assessed_at = Column(DateTime(timezone=True))
    assessment_frequency = Column(String, default="weekly")  # daily, weekly, monthly
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    organization_id = Column(Integer, ForeignKey("organizations.id"))
    organization = relationship("Organization", back_populates="controls")
    evidence = relationship("Evidence", back_populates="control")
