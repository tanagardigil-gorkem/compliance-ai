import httpx
from typing import Dict, Any, List
from datetime import datetime
from .base import BaseIntegration


class SnykIntegration(BaseIntegration):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.base_url = "https://api.snyk.io/v1"
        self.token = config.get("api_token")
        self.org_id = config.get("org_id")
    
    async def authenticate(self) -> bool:
        if not self.token:
            return False
        headers = {"Authorization": f"token {self.token}"}
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/user/me", headers=headers)
            return response.status_code == 200
    
    async def test_connection(self) -> bool:
        return await self.authenticate()
    
    async def collect_evidence(self, control_requirements: Dict[str, Any]) -> List[Dict[str, Any]]:
        evidence = []
        
        if "vulnerability_scan" in control_requirements:
            vuln_evidence = await self._collect_vulnerability_evidence()
            evidence.extend(vuln_evidence)
        
        if "project_monitoring" in control_requirements:
            project_evidence = await self._collect_project_monitoring()
            evidence.extend(project_evidence)
        
        return evidence
    
    async def get_supported_controls(self) -> List[str]:
        return [
            "snyk_vulnerability_scan",
            "snyk_project_monitoring",
            "snyk_license_compliance"
        ]
    
    async def _collect_vulnerability_evidence(self) -> List[Dict[str, Any]]:
        evidence = []
        headers = {"Authorization": f"token {self.token}"}
        
        try:
            async with httpx.AsyncClient() as client:
                # Get all projects in the organization
                projects_response = await client.get(
                    f"{self.base_url}/org/{self.org_id}/projects",
                    headers=headers
                )
                
                if projects_response.status_code == 200:
                    projects = projects_response.json().get("projects", [])
                    
                    total_critical = 0
                    total_high = 0
                    total_medium = 0
                    total_low = 0
                    project_details = []
                    
                    for project in projects:
                        project_id = project["id"]
                        project_name = project.get("name", "Unknown")
                        
                        # Get issues for each project
                        issues_response = await client.post(
                            f"{self.base_url}/org/{self.org_id}/project/{project_id}/issues",
                            headers=headers,
                            json={"filters": {"severities": ["critical", "high", "medium", "low"]}}
                        )
                        
                        if issues_response.status_code == 200:
                            issues_data = issues_response.json()
                            issues = issues_data.get("issues", {})
                            vulns = issues.get("vulnerabilities", [])
                            
                            critical = sum(1 for v in vulns if v.get("severity") == "critical")
                            high = sum(1 for v in vulns if v.get("severity") == "high")
                            medium = sum(1 for v in vulns if v.get("severity") == "medium")
                            low = sum(1 for v in vulns if v.get("severity") == "low")
                            
                            total_critical += critical
                            total_high += high
                            total_medium += medium
                            total_low += low
                            
                            project_details.append({
                                "project_name": project_name,
                                "project_id": project_id,
                                "critical": critical,
                                "high": high,
                                "medium": medium,
                                "low": low,
                                "total_vulnerabilities": len(vulns),
                                "last_tested": project.get("lastTestedDate")
                            })
                    
                    is_compliant = total_critical == 0 and total_high == 0
                    score = max(0, 100 - (total_critical * 25) - (total_high * 10) - (total_medium * 3))
                    
                    evidence.append({
                        "control_id": "snyk_vulnerability_scan",
                        "evidence_type": "api_response",
                        "title": "Snyk Vulnerability Scan Results",
                        "raw_data": {
                            "projects": project_details,
                            "total_projects": len(project_details),
                            "summary": {
                                "critical": total_critical,
                                "high": total_high,
                                "medium": total_medium,
                                "low": total_low
                            }
                        },
                        "is_compliant": is_compliant,
                        "compliance_score": max(0, min(100, score)),
                        "collected_at": datetime.utcnow().isoformat()
                    })
                    
        except Exception as e:
            evidence.append({
                "control_id": "snyk_vulnerability_scan",
                "evidence_type": "api_response",
                "title": "Snyk Vulnerability Scan - Error",
                "raw_data": {"error": str(e)},
                "is_compliant": False,
                "compliance_score": 0,
                "collected_at": datetime.utcnow().isoformat()
            })
        
        return evidence
    
    async def _collect_project_monitoring(self) -> List[Dict[str, Any]]:
        evidence = []
        headers = {"Authorization": f"token {self.token}"}
        
        try:
            async with httpx.AsyncClient() as client:
                projects_response = await client.get(
                    f"{self.base_url}/org/{self.org_id}/projects",
                    headers=headers
                )
                
                if projects_response.status_code == 200:
                    projects = projects_response.json().get("projects", [])
                    
                    monitored = []
                    unmonitored = []
                    
                    for project in projects:
                        project_info = {
                            "name": project.get("name"),
                            "id": project["id"],
                            "type": project.get("type"),
                            "last_tested": project.get("lastTestedDate"),
                            "is_monitored": project.get("isMonitored", False)
                        }
                        
                        if project_info["is_monitored"]:
                            monitored.append(project_info)
                        else:
                            unmonitored.append(project_info)
                    
                    total = len(projects)
                    monitored_pct = (len(monitored) / total * 100) if total > 0 else 0
                    
                    evidence.append({
                        "control_id": "snyk_project_monitoring",
                        "evidence_type": "api_response",
                        "title": "Snyk Project Monitoring Status",
                        "raw_data": {
                            "monitored_projects": monitored,
                            "unmonitored_projects": unmonitored,
                            "total_projects": total,
                            "monitored_percentage": monitored_pct
                        },
                        "is_compliant": monitored_pct == 100,
                        "compliance_score": int(monitored_pct),
                        "collected_at": datetime.utcnow().isoformat()
                    })
                    
        except Exception as e:
            evidence.append({
                "control_id": "snyk_project_monitoring",
                "evidence_type": "api_response",
                "title": "Snyk Project Monitoring - Error",
                "raw_data": {"error": str(e)},
                "is_compliant": False,
                "compliance_score": 0,
                "collected_at": datetime.utcnow().isoformat()
            })
        
        return evidence
