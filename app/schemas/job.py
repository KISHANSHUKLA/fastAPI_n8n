from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class JobBase(BaseModel):
    workflow_id: str
    input_payload: Optional[Dict[str, Any]] = None

class JobCreate(JobBase):
    pass

class JobResponse(JobBase):
    id: int
    tenant_id: int
    user_id: int
    status: str
    result: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
