from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from typing import Dict, Any, List
from datetime import datetime
from .base import BaseIntegration


class GoogleWorkspaceIntegration(BaseIntegration):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.credentials = Credentials(
            token=config.get("access_token"),
            refresh_token=config.get("refresh_token"),
            token_uri="https://oauth2.googleapis.com/token",
            client_id=config.get("client_id"),
            client_secret=config.get("client_secret")
        )
        self.domain = config.get("domain")
    
    async def authenticate(self) -> bool:
        """Test Google Workspace authentication"""
        try:
            service = build('admin', 'directory_v1', credentials=self.credentials)
            # Test by getting a single user
            results = service.users().list(domain=self.domain, maxResults=1).execute()
            return True
        except Exception:
            return False
    
    async def test_connection(self) -> bool:
        """Test Google Workspace API connection"""
        return await self.authenticate()
    
    async def collect_evidence(self, control_requirements: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Collect Google Workspace compliance evidence"""
        evidence = []
        
        # Collect MFA enforcement evidence
        if "mfa_enforcement" in control_requirements:
            mfa_evidence = await self._collect_mfa_evidence()
            evidence.extend(mfa_evidence)
        
        # Collect user management evidence
        if "user_management" in control_requirements:
            user_evidence = await self._collect_user_management()
            evidence.extend(user_evidence)
        
        return evidence
    
    async def get_supported_controls(self) -> List[str]:
        """Return supported Google Workspace control IDs"""
        return [
            "google_mfa_enforcement",
            "google_user_management",
            "google_2fa_policy",
            "google_session_management"
        ]
    
    async def _collect_mfa_evidence(self) -> List[Dict[str, Any]]:
        """Collect MFA enforcement evidence"""
        evidence = []
        
        try:
            service = build('admin', 'directory_v1', credentials=self.credentials)
            
            # Get organization's 2FA enforcement policy
            org_units = service.orgunits().list(customerId='my_customer').execute()
            
            # Get users and their 2FA status
            users = service.users().list(domain=self.domain, query='isSuspended=false').execute()
            
            mfa_enabled_users = 0
            total_users = 0
            user_details = []
            
            for user in users.get('users', []):
                total_users += 1
                user_info = {
                    'email': user['primaryEmail'],
                    'name': user['name']['fullName'],
                    'is_admin': user.get('isAdmin', False),
                    'last_login': user.get('lastLoginTime')
                }
                
                # Check if user has 2FA enrolled (this requires additional API calls)
                # For now, we'll mark this as needing additional investigation
                user_info['mfa_status'] = 'unknown'
                user_details.append(user_info)
            
            evidence_item = {
                "control_id": "google_mfa_enforcement",
                "evidence_type": "api_response",
                "title": "Google Workspace MFA Enforcement",
                "raw_data": {
                    "organization_units": org_units,
                    "users": user_details,
                    "total_users": total_users,
                    "domain": self.domain
                },
                "is_compliant": False,  # Will be updated after actual MFA status check
                "compliance_score": 0,  # Will be calculated based on MFA adoption
                "collected_at": datetime.utcnow().isoformat()
            }
            evidence.append(evidence_item)
            
        except Exception as e:
            evidence_item = {
                "control_id": "google_mfa_enforcement",
                "evidence_type": "api_response",
                "title": "Google Workspace MFA Enforcement",
                "raw_data": {"error": str(e)},
                "is_compliant": False,
                "compliance_score": 0,
                "collected_at": datetime.utcnow().isoformat()
            }
            evidence.append(evidence_item)
        
        return evidence
    
    async def _collect_user_management(self) -> List[Dict[str, Any]]:
        """Collect user management evidence"""
        evidence = []
        
        try:
            service = build('admin', 'directory_v1', credentials=self.credentials)
            
            # Get all users
            users = service.users().list(domain=self.domain).execute()
            
            active_users = []
            suspended_users = []
            admin_users = []
            
            for user in users.get('users', []):
                user_info = {
                    'email': user['primaryEmail'],
                    'name': user['name']['fullName'],
                    'created': user.get('creationTime'),
                    'last_login': user.get('lastLoginTime'),
                    'is_admin': user.get('isAdmin', False),
                    'is_suspended': user.get('suspended', False)
                }
                
                if user_info['is_suspended']:
                    suspended_users.append(user_info)
                else:
                    active_users.append(user_info)
                
                if user_info['is_admin']:
                    admin_users.append(user_info)
            
            evidence_item = {
                "control_id": "google_user_management",
                "evidence_type": "api_response",
                "title": "Google Workspace User Management",
                "raw_data": {
                    "active_users": active_users,
                    "suspended_users": suspended_users,
                    "admin_users": admin_users,
                    "total_active": len(active_users),
                    "total_suspended": len(suspended_users),
                    "total_admins": len(admin_users)
                },
                "is_compliant": len(admin_users) > 0 and len(active_users) > 0,
                "compliance_score": 100 if len(admin_users) > 0 and len(active_users) > 0 else 50,
                "collected_at": datetime.utcnow().isoformat()
            }
            evidence.append(evidence_item)
            
        except Exception as e:
            evidence_item = {
                "control_id": "google_user_management",
                "evidence_type": "api_response",
                "title": "Google Workspace User Management",
                "raw_data": {"error": str(e)},
                "is_compliant": False,
                "compliance_score": 0,
                "collected_at": datetime.utcnow().isoformat()
            }
            evidence.append(evidence_item)
        
        return evidence
