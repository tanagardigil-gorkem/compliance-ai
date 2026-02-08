import httpx
from typing import Dict, Any, List
from datetime import datetime
from .base import BaseIntegration


class GitHubIntegration(BaseIntegration):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.base_url = "https://api.github.com"
        self.token = config.get("access_token")
        self.org_name = config.get("organization")
    
    async def authenticate(self) -> bool:
        """Test GitHub authentication"""
        if not self.token:
            return False
        
        headers = {"Authorization": f"token {self.token}"}
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{self.base_url}/user", headers=headers)
            return response.status_code == 200
    
    async def test_connection(self) -> bool:
        """Test GitHub API connection"""
        return await self.authenticate()
    
    async def collect_evidence(self, control_requirements: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Collect GitHub compliance evidence"""
        evidence = []
        
        # Collect branch protection evidence
        if "branch_protection" in control_requirements:
            branch_evidence = await self._collect_branch_protection()
            evidence.extend(branch_evidence)
        
        # Collect repository security settings
        if "repo_security" in control_requirements:
            security_evidence = await self._collect_repo_security()
            evidence.extend(security_evidence)
        
        # Collect commit signing evidence
        if "commit_signing" in control_requirements:
            signing_evidence = await self._collect_commit_signing()
            evidence.extend(signing_evidence)
        
        return evidence
    
    async def get_supported_controls(self) -> List[str]:
        """Return supported GitHub control IDs"""
        return [
            "github_branch_protection",
            "github_repo_security",
            "github_commit_signing",
            "github_pr_approval",
            "github_2fa_required"
        ]
    
    async def _collect_branch_protection(self) -> List[Dict[str, Any]]:
        """Collect branch protection settings"""
        headers = {"Authorization": f"token {self.token}"}
        evidence = []
        
        async with httpx.AsyncClient() as client:
            # Get all repositories
            repos_response = await client.get(
                f"{self.base_url}/orgs/{self.org_name}/repos",
                headers=headers
            )
            
            if repos_response.status_code == 200:
                repos = repos_response.json()
                
                for repo in repos:
                    repo_name = repo["name"]
                    # Get branch protection for default branch
                    branch_response = await client.get(
                        f"{self.base_url}/repos/{self.org_name}/{repo_name}/branches/{repo['default_branch']}/protection",
                        headers=headers
                    )
                    
                    evidence_item = {
                        "control_id": "github_branch_protection",
                        "evidence_type": "api_response",
                        "title": f"Branch Protection - {repo_name}",
                        "raw_data": branch_response.json() if branch_response.status_code == 200 else None,
                        "is_compliant": branch_response.status_code == 200,
                        "compliance_score": 100 if branch_response.status_code == 200 else 0,
                        "collected_at": datetime.utcnow().isoformat()
                    }
                    evidence.append(evidence_item)
        
        return evidence
    
    async def _collect_repo_security(self) -> List[Dict[str, Any]]:
        """Collect repository security settings"""
        headers = {"Authorization": f"token {self.token}"}
        evidence = []
        
        async with httpx.AsyncClient() as client:
            repos_response = await client.get(
                f"{self.base_url}/orgs/{self.org_name}/repos",
                headers=headers
            )
            
            if repos_response.status_code == 200:
                repos = repos_response.json()
                
                for repo in repos:
                    repo_name = repo["name"]
                    
                    # Check if repository is private
                    is_private = repo.get("private", False)
                    
                    # Get vulnerability alerts
                    vuln_response = await client.get(
                        f"{self.base_url}/repos/{self.org_name}/{repo_name}/vulnerability-alerts",
                        headers=headers
                    )
                    
                    evidence_item = {
                        "control_id": "github_repo_security",
                        "evidence_type": "api_response",
                        "title": f"Repository Security - {repo_name}",
                        "raw_data": {
                            "private": is_private,
                            "vulnerability_alerts_enabled": vuln_response.status_code == 204,
                            "archived": repo.get("archived", False)
                        },
                        "is_compliant": is_private and vuln_response.status_code == 204,
                        "compliance_score": 100 if is_private and vuln_response.status_code == 204 else 50,
                        "collected_at": datetime.utcnow().isoformat()
                    }
                    evidence.append(evidence_item)
        
        return evidence
    
    async def _collect_commit_signing(self) -> List[Dict[str, Any]]:
        """Collect commit signing requirements"""
        headers = {"Authorization": f"token {self.token}"}
        evidence = []
        
        async with httpx.AsyncClient() as client:
            repos_response = await client.get(
                f"{self.base_url}/orgs/{self.org_name}/repos",
                headers=headers
            )
            
            if repos_response.status_code == 200:
                repos = repos_response.json()
                
                for repo in repos:
                    repo_name = repo["name"]
                    
                    # Get branch protection to check commit signing requirements
                    branch_response = await client.get(
                        f"{self.base_url}/repos/{self.org_name}/{repo_name}/branches/{repo['default_branch']}/protection",
                        headers=headers
                    )
                    
                    if branch_response.status_code == 200:
                        protection = branch_response.json()
                        required_signers = protection.get("required_signatures", {}).get("enabled", False)
                        
                        evidence_item = {
                            "control_id": "github_commit_signing",
                            "evidence_type": "api_response",
                            "title": f"Commit Signing - {repo_name}",
                            "raw_data": protection,
                            "is_compliant": required_signers,
                            "compliance_score": 100 if required_signers else 0,
                            "collected_at": datetime.utcnow().isoformat()
                        }
                        evidence.append(evidence_item)
        
        return evidence
