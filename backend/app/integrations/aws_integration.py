import boto3
from typing import Dict, Any, List
from datetime import datetime
from .base import BaseIntegration


class AWSIntegration(BaseIntegration):
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.session = boto3.Session(
            aws_access_key_id=config.get("aws_access_key_id"),
            aws_secret_access_key=config.get("aws_secret_access_key"),
            region_name=config.get("region", "us-east-1")
        )
    
    async def authenticate(self) -> bool:
        try:
            sts = self.session.client("sts")
            sts.get_caller_identity()
            return True
        except Exception:
            return False
    
    async def test_connection(self) -> bool:
        return await self.authenticate()
    
    async def collect_evidence(self, control_requirements: Dict[str, Any]) -> List[Dict[str, Any]]:
        evidence = []
        
        if "s3_bucket_config" in control_requirements:
            s3_evidence = await self._collect_s3_evidence()
            evidence.extend(s3_evidence)
        
        if "iam_least_privilege" in control_requirements:
            iam_evidence = await self._collect_iam_evidence()
            evidence.extend(iam_evidence)
        
        if "cloudtrail_logging" in control_requirements:
            ct_evidence = await self._collect_cloudtrail_evidence()
            evidence.extend(ct_evidence)
        
        return evidence
    
    async def get_supported_controls(self) -> List[str]:
        return [
            "aws_s3_bucket_private",
            "aws_s3_encryption",
            "aws_iam_least_privilege",
            "aws_iam_mfa",
            "aws_cloudtrail_enabled",
            "aws_config_enabled"
        ]
    
    async def _collect_s3_evidence(self) -> List[Dict[str, Any]]:
        evidence = []
        try:
            s3 = self.session.client("s3")
            buckets = s3.list_buckets().get("Buckets", [])
            
            for bucket in buckets:
                bucket_name = bucket["Name"]
                
                # Check public access block
                try:
                    public_access = s3.get_public_access_block(Bucket=bucket_name)
                    config = public_access.get("PublicAccessBlockConfiguration", {})
                    is_private = all([
                        config.get("BlockPublicAcls", False),
                        config.get("IgnorePublicAcls", False),
                        config.get("BlockPublicPolicy", False),
                        config.get("RestrictPublicBuckets", False)
                    ])
                except Exception:
                    is_private = False
                
                # Check encryption
                try:
                    encryption = s3.get_bucket_encryption(Bucket=bucket_name)
                    is_encrypted = True
                    encryption_rules = encryption.get("ServerSideEncryptionConfiguration", {}).get("Rules", [])
                except Exception:
                    is_encrypted = False
                    encryption_rules = []
                
                # Check versioning
                try:
                    versioning = s3.get_bucket_versioning(Bucket=bucket_name)
                    is_versioned = versioning.get("Status") == "Enabled"
                except Exception:
                    is_versioned = False
                
                score = sum([
                    40 if is_private else 0,
                    30 if is_encrypted else 0,
                    30 if is_versioned else 0
                ])
                
                evidence.append({
                    "control_id": "aws_s3_bucket_private",
                    "evidence_type": "api_response",
                    "title": f"S3 Bucket Config - {bucket_name}",
                    "raw_data": {
                        "bucket_name": bucket_name,
                        "is_private": is_private,
                        "is_encrypted": is_encrypted,
                        "encryption_rules": encryption_rules,
                        "is_versioned": is_versioned,
                        "created": bucket["CreationDate"].isoformat()
                    },
                    "is_compliant": is_private and is_encrypted,
                    "compliance_score": score,
                    "collected_at": datetime.utcnow().isoformat()
                })
        except Exception as e:
            evidence.append({
                "control_id": "aws_s3_bucket_private",
                "evidence_type": "api_response",
                "title": "S3 Bucket Config - Error",
                "raw_data": {"error": str(e)},
                "is_compliant": False,
                "compliance_score": 0,
                "collected_at": datetime.utcnow().isoformat()
            })
        
        return evidence
    
    async def _collect_iam_evidence(self) -> List[Dict[str, Any]]:
        evidence = []
        try:
            iam = self.session.client("iam")
            
            # Get all IAM users
            users = iam.list_users().get("Users", [])
            user_details = []
            mfa_count = 0
            
            for user in users:
                username = user["UserName"]
                
                # Check MFA devices
                mfa_devices = iam.list_mfa_devices(UserName=username).get("MFADevices", [])
                has_mfa = len(mfa_devices) > 0
                if has_mfa:
                    mfa_count += 1
                
                # Get access keys
                access_keys = iam.list_access_keys(UserName=username).get("AccessKeyMetadata", [])
                
                # Get attached policies
                attached_policies = iam.list_attached_user_policies(UserName=username).get("AttachedPolicies", [])
                
                user_details.append({
                    "username": username,
                    "has_mfa": has_mfa,
                    "mfa_device_count": len(mfa_devices),
                    "access_key_count": len(access_keys),
                    "attached_policies": [p["PolicyName"] for p in attached_policies],
                    "created": user["CreateDate"].isoformat()
                })
            
            total_users = len(users)
            mfa_percentage = (mfa_count / total_users * 100) if total_users > 0 else 0
            
            evidence.append({
                "control_id": "aws_iam_least_privilege",
                "evidence_type": "api_response",
                "title": "AWS IAM Users & MFA Status",
                "raw_data": {
                    "users": user_details,
                    "total_users": total_users,
                    "mfa_enabled_count": mfa_count,
                    "mfa_percentage": mfa_percentage
                },
                "is_compliant": mfa_percentage == 100,
                "compliance_score": int(mfa_percentage),
                "collected_at": datetime.utcnow().isoformat()
            })
            
            # Check IAM roles
            roles = iam.list_roles().get("Roles", [])
            role_details = []
            
            for role in roles:
                role_name = role["RoleName"]
                attached_policies = iam.list_attached_role_policies(RoleName=role_name).get("AttachedPolicies", [])
                
                has_admin = any("AdministratorAccess" in p["PolicyName"] for p in attached_policies)
                
                role_details.append({
                    "role_name": role_name,
                    "attached_policies": [p["PolicyName"] for p in attached_policies],
                    "has_admin_access": has_admin,
                    "created": role["CreateDate"].isoformat()
                })
            
            admin_roles = sum(1 for r in role_details if r["has_admin_access"])
            
            evidence.append({
                "control_id": "aws_iam_least_privilege",
                "evidence_type": "api_response",
                "title": "AWS IAM Roles - Least Privilege Check",
                "raw_data": {
                    "roles": role_details,
                    "total_roles": len(role_details),
                    "admin_roles_count": admin_roles
                },
                "is_compliant": admin_roles <= 2,
                "compliance_score": max(0, 100 - (admin_roles * 20)),
                "collected_at": datetime.utcnow().isoformat()
            })
            
        except Exception as e:
            evidence.append({
                "control_id": "aws_iam_least_privilege",
                "evidence_type": "api_response",
                "title": "AWS IAM - Error",
                "raw_data": {"error": str(e)},
                "is_compliant": False,
                "compliance_score": 0,
                "collected_at": datetime.utcnow().isoformat()
            })
        
        return evidence
    
    async def _collect_cloudtrail_evidence(self) -> List[Dict[str, Any]]:
        evidence = []
        try:
            ct = self.session.client("cloudtrail")
            trails = ct.describe_trails().get("trailList", [])
            
            trail_details = []
            for trail in trails:
                trail_name = trail["Name"]
                
                # Get trail status
                status = ct.get_trail_status(Name=trail_name)
                
                trail_details.append({
                    "trail_name": trail_name,
                    "is_multi_region": trail.get("IsMultiRegionTrail", False),
                    "is_logging": status.get("IsLogging", False),
                    "s3_bucket": trail.get("S3BucketName"),
                    "has_log_file_validation": trail.get("LogFileValidationEnabled", False),
                    "kms_key_id": trail.get("KmsKeyId")
                })
            
            all_logging = all(t["is_logging"] for t in trail_details) if trail_details else False
            has_multi_region = any(t["is_multi_region"] for t in trail_details)
            
            score = sum([
                40 if all_logging else 0,
                30 if has_multi_region else 0,
                30 if len(trail_details) > 0 else 0
            ])
            
            evidence.append({
                "control_id": "aws_cloudtrail_enabled",
                "evidence_type": "api_response",
                "title": "AWS CloudTrail Configuration",
                "raw_data": {
                    "trails": trail_details,
                    "total_trails": len(trail_details),
                    "all_logging": all_logging,
                    "has_multi_region": has_multi_region
                },
                "is_compliant": all_logging and has_multi_region,
                "compliance_score": score,
                "collected_at": datetime.utcnow().isoformat()
            })
            
        except Exception as e:
            evidence.append({
                "control_id": "aws_cloudtrail_enabled",
                "evidence_type": "api_response",
                "title": "AWS CloudTrail - Error",
                "raw_data": {"error": str(e)},
                "is_compliant": False,
                "compliance_score": 0,
                "collected_at": datetime.utcnow().isoformat()
            })
        
        return evidence
