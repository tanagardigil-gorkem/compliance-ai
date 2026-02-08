from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from app.models.control import Control, ControlCategory, ControlStatus
from app.models.evidence import Evidence
from datetime import datetime, timedelta


class ComplianceScoringService:
    """Service for calculating compliance scores across controls and categories."""
    
    CATEGORY_WEIGHTS = {
        ControlCategory.ACCESS_CONTROL: 0.30,
        ControlCategory.CHANGE_MANAGEMENT: 0.25,
        ControlCategory.VULNERABILITY_MANAGEMENT: 0.25,
        ControlCategory.INFRASTRUCTURE_SECURITY: 0.20,
    }
    
    def __init__(self, db: Session):
        self.db = db
    
    def calculate_overall_score(self, organization_id: int) -> Dict[str, Any]:
        """Calculate the overall compliance score for an organization."""
        controls = self.db.query(Control).filter(
            Control.organization_id == organization_id,
            Control.is_active == True
        ).all()
        
        if not controls:
            return {
                "overall_score": 0,
                "categories": {},
                "total_controls": 0,
                "passed_controls": 0,
                "failed_controls": 0,
                "unknown_controls": 0,
                "last_assessed": None
            }
        
        category_scores = {}
        for category in ControlCategory:
            category_controls = [c for c in controls if c.category == category]
            if category_controls:
                category_scores[category.value] = self._calculate_category_score(
                    category, category_controls, organization_id
                )
            else:
                category_scores[category.value] = {
                    "score": 0,
                    "weight": self.CATEGORY_WEIGHTS.get(category, 0.25),
                    "controls_total": 0,
                    "controls_passed": 0,
                    "controls_failed": 0,
                    "controls_unknown": 0,
                    "evidence_freshness": "none"
                }
        
        # Calculate weighted overall score
        weighted_score = 0
        total_weight = 0
        for cat_value, cat_data in category_scores.items():
            category_enum = ControlCategory(cat_value)
            weight = self.CATEGORY_WEIGHTS.get(category_enum, 0.25)
            if cat_data["controls_total"] > 0:
                weighted_score += cat_data["score"] * weight
                total_weight += weight
        
        overall_score = int(weighted_score / total_weight) if total_weight > 0 else 0
        
        passed = sum(1 for c in controls if c.status == ControlStatus.PASS)
        failed = sum(1 for c in controls if c.status == ControlStatus.FAIL)
        unknown = sum(1 for c in controls if c.status == ControlStatus.UNKNOWN)
        
        last_assessed = max(
            (c.last_assessed_at for c in controls if c.last_assessed_at),
            default=None
        )
        
        return {
            "overall_score": overall_score,
            "categories": category_scores,
            "total_controls": len(controls),
            "passed_controls": passed,
            "failed_controls": failed,
            "unknown_controls": unknown,
            "last_assessed": last_assessed.isoformat() if last_assessed else None
        }
    
    def _calculate_category_score(
        self,
        category: ControlCategory,
        controls: List[Control],
        organization_id: int
    ) -> Dict[str, Any]:
        """Calculate score for a specific control category."""
        passed = sum(1 for c in controls if c.status == ControlStatus.PASS)
        failed = sum(1 for c in controls if c.status == ControlStatus.FAIL)
        unknown = sum(1 for c in controls if c.status == ControlStatus.UNKNOWN)
        total = len(controls)
        
        # Base score from pass/fail ratio
        base_score = (passed / total * 100) if total > 0 else 0
        
        # Evidence freshness factor
        freshness = self._assess_evidence_freshness(controls, organization_id)
        freshness_multiplier = {
            "fresh": 1.0,
            "stale": 0.8,
            "expired": 0.5,
            "none": 0.0
        }.get(freshness, 0.0)
        
        adjusted_score = int(base_score * freshness_multiplier)
        
        return {
            "score": adjusted_score,
            "weight": self.CATEGORY_WEIGHTS.get(category, 0.25),
            "controls_total": total,
            "controls_passed": passed,
            "controls_failed": failed,
            "controls_unknown": unknown,
            "evidence_freshness": freshness
        }
    
    def _assess_evidence_freshness(
        self,
        controls: List[Control],
        organization_id: int
    ) -> str:
        """Assess the freshness of evidence for a set of controls."""
        control_ids = [c.id for c in controls]
        
        latest_evidence = self.db.query(Evidence).filter(
            Evidence.control_id.in_(control_ids),
            Evidence.organization_id == organization_id,
            Evidence.is_archived == False
        ).order_by(Evidence.collected_at.desc()).first()
        
        if not latest_evidence:
            return "none"
        
        now = datetime.utcnow()
        age = now - latest_evidence.collected_at.replace(tzinfo=None)
        
        if age <= timedelta(days=7):
            return "fresh"
        elif age <= timedelta(days=30):
            return "stale"
        else:
            return "expired"
    
    def get_control_details(
        self,
        control_id: int,
        organization_id: int
    ) -> Dict[str, Any]:
        """Get detailed compliance info for a specific control."""
        control = self.db.query(Control).filter(
            Control.id == control_id,
            Control.organization_id == organization_id
        ).first()
        
        if not control:
            return None
        
        evidence_list = self.db.query(Evidence).filter(
            Evidence.control_id == control_id,
            Evidence.organization_id == organization_id,
            Evidence.is_archived == False
        ).order_by(Evidence.collected_at.desc()).limit(10).all()
        
        evidence_summary = []
        for ev in evidence_list:
            evidence_summary.append({
                "id": ev.id,
                "title": ev.title,
                "evidence_type": ev.evidence_type,
                "is_compliant": ev.is_compliant,
                "compliance_score": ev.compliance_score,
                "collected_at": ev.collected_at.isoformat() if ev.collected_at else None,
                "integration_id": ev.integration_id
            })
        
        avg_score = 0
        if evidence_list:
            scores = [e.compliance_score for e in evidence_list if e.compliance_score is not None]
            avg_score = int(sum(scores) / len(scores)) if scores else 0
        
        return {
            "control_id": control.id,
            "name": control.name,
            "description": control.description,
            "category": control.category.value,
            "framework": control.framework,
            "status": control.status.value,
            "last_assessed_at": control.last_assessed_at.isoformat() if control.last_assessed_at else None,
            "average_evidence_score": avg_score,
            "evidence_count": len(evidence_list),
            "evidence": evidence_summary
        }
