from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.user import User
from app.models.job import Job
from app.schemas.job import JobCreate, JobResponse
from app.services.n8n_service import n8n_service
from app.core.context import get_tenant_id

router = APIRouter(prefix="/api/v1/jobs", tags=["Jobs"])

@router.get("/", response_model=List[JobResponse])
def list_jobs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100
):
    # Tenant filtering handled by explicit filter in query
    tenant_id = get_tenant_id()
    jobs = db.query(Job).filter(Job.tenant_id == tenant_id).offset(skip).limit(limit).all()
    return jobs

@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tenant_id = get_tenant_id()
    job = db.query(Job).filter(Job.id == job_id, Job.tenant_id == tenant_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@router.post("/run", response_model=JobResponse)
def run_job(
    job_in: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tenant_id = get_tenant_id()
    
    # 1. Create Job record
    new_job = Job(
        tenant_id=tenant_id,
        user_id=current_user.id,
        workflow_id=job_in.workflow_id,
        input_payload=job_in.input_payload,
        status="pending"
    )
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    
    # 2. Trigger n8n
    # We send the job_id so n8n can call back
    payload_to_n8n = {
        "job_id": new_job.id,
        "tenant_id": tenant_id,
        "payload": job_in.input_payload or {}
    }
    
    success = n8n_service.trigger_workflow(job_in.workflow_id, payload_to_n8n)
    
    if success:
        new_job.status = "processing"
    else:
        new_job.status = "failed"
        new_job.error_message = "Failed to trigger n8n workflow"
    
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    
    return new_job
