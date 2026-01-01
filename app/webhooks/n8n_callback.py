from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Dict, Any, Optional

from app.core.database import get_db
from app.models.job import Job

router = APIRouter(prefix="/webhooks/n8n", tags=["Webhooks"])

class N8nCallback(BaseModel):
    job_id: int
    status: str # completed, failed
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

@router.post("/callback", status_code=status.HTTP_200_OK)
def n8n_callback(
    payload: N8nCallback,
    db: Session = Depends(get_db)
):
    """
    Webhook endpoint for n8n to report job completion/failure.
    """
    job = db.query(Job).filter(Job.id == payload.job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    job.status = payload.status
    if payload.result:
        job.result = payload.result
    if payload.error:
        job.error_message = payload.error
        
    db.add(job)
    db.commit()
    
    return {"status": "ok"}
