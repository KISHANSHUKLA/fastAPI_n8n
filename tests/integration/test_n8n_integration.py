import pytest
from unittest.mock import patch, MagicMock

def test_job_lifecycle_mocked_n8n(client, auth_header, db_session):
    """
    Test the full lifecycle of a job, but with N8N mocked.
    FastAPI -> Job Created -> N8N Triggered (Mocked) -> Job Pending -> Callback -> Job Completed
    """
    from app.models.job import Job
    from app.services.n8n_service import n8n_service
    
    # 1. Mock n8n trigger
    with patch("app.services.n8n_service.requests.post") as mock_post:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response
        
        # 2. PROPOSE Job
        payload = {"workflow_id": "integration-test-wf", "input_payload": {"data": 123}}
        resp = client.post("/api/v1/jobs/run", json=payload, headers=auth_header)
        
        assert resp.status_code == 200
        job_data = resp.json()
        job_id = job_data["id"]
        assert job_data["status"] == "pending" or job_data["status"] == "processing"
        
        # Verify n8n called
        mock_post.assert_called_once()
        
    # 3. Simulate Callback
    # The job is now in DB waiting. N8n would process and call back.
    callback_payload = {
        "job_id": job_id,
        "status": "completed",
        "result": {"output": "Integration Success"}
    }
    
    # Callback doesn't require auth in current impl (common pattern)
    cb_resp = client.post("/webhooks/n8n/callback", json=callback_payload)
    assert cb_resp.status_code == 200
    
    # 4. Verify Job Final State
    get_resp = client.get(f"/api/v1/jobs/{job_id}", headers=auth_header)
    final_job = get_resp.json()
    assert final_job["status"] == "completed"
    assert final_job["result"]["output"] == "Integration Success"
