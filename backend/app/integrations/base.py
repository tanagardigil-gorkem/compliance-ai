from abc import ABC, abstractmethod
from typing import Dict, Any, List
from datetime import datetime


class BaseIntegration(ABC):
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.name = self.__class__.__name__.replace("Integration", "").lower()
    
    @abstractmethod
    async def authenticate(self) -> bool:
        """Authenticate with the integration service"""
        pass
    
    @abstractmethod
    async def test_connection(self) -> bool:
        """Test if the integration is working"""
        pass
    
    @abstractmethod
    async def collect_evidence(self, control_requirements: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Collect compliance evidence for given controls"""
        pass
    
    @abstractmethod
    async def get_supported_controls(self) -> List[str]:
        """Return list of supported control IDs"""
        pass
    
    def get_last_sync_time(self) -> datetime:
        """Get the last successful sync time"""
        return self.config.get("last_sync_at")
    
    def update_sync_status(self, status: str, error: str = None):
        """Update the sync status"""
        self.config["sync_status"] = status
        if error:
            self.config["sync_error"] = error
        self.config["last_sync_at"] = datetime.utcnow()
