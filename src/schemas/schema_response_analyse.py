from pydantic import BaseModel
from typing import Optional, Any

class JobSubmissionResponse(BaseModel):
    job_id: str

class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    estimated_wait_time: Optional[int] = None
    result: Optional[Any] = None
    error: Optional[str] = None
