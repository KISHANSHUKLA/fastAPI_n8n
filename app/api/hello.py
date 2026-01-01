from fastapi import APIRouter, HTTPException, Depends
from app.services.n8n_service import n8n_service
from pydantic import BaseModel
from app.api.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/v1/hello", tags=["Hello"])

@router.post("/", summary="Trigger Hello World Workflow")
async def say_hello(
    name: str = "User",
    current_user: User = Depends(get_current_user)
):
    print(current_user)
    """
    Triggers the 'hello' n8n workflow. Requires Authentication.
    """
    payload = {"name": name, "user": current_user.email}
    
    # Trigger the 'hello' webhook in n8n
    # Webhook URL: http://localhost:5678/webhook/hello-print
    result = n8n_service.trigger_workflow("hello-print", payload, method="GET")
    
    return {
        "message": "Workflow triggered attempt completed", 
        "sent_payload": payload, 
        "n8n_status": result["status"],
        "n8n_response": result["data"]
    }
