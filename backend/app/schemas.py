from pydantic import BaseModel, HttpUrl
from datetime import datetime
from typing import Optional, List, Dict, Any

class ScanRequest(BaseModel):
    repo_url: HttpUrl

class Vulnerability(BaseModel):
    id: str
    package: str
    severity: str
    description: str
    fix_recommendation: Optional[str] = None

class ScanResult(BaseModel):
    vulnerabilities: List[Vulnerability]
    summary: Dict[str, int]  # e.g., {"critical": 1, "high": 2, ...}

class ScanResponse(BaseModel):
    id: int
    repo_url: str
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    result: Optional[ScanResult] = None
    error_message: Optional[str] = None

    class Config:
        from_attributes = True
