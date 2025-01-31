from fastapi import APIRouter, HTTPException, Header, Depends
from celery.result import AsyncResult
from src.celery_app import celery_app
from src.schemas import BaseConversationFlowAnalysisRequest
from src.services.api_security.api_key import verify_and_deduct_credits
from typing import Annotated

router = APIRouter()

async def validate_api_key(authorization: Annotated[str, Header()]):
    """
    Validates API key using the Bearer token scheme and deducts credits.
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid API key format. Use 'Bearer <API_KEY>'")
    
    api_key = authorization.split(" ")[1]
    return await verify_and_deduct_credits(api_key, cost=1)  # Assuming cost=1 for job submission

@router.post("/analyse-conversation")
async def submit_conversation(
    request: BaseConversationFlowAnalysisRequest,
    api_key_data: dict = Depends(validate_api_key),
):
    """
    Enqueues a conversation analysis job and returns a job ID.
    Requires API key authentication via Bearer token.
    """
    task = celery_app.send_task(
        "src.services.main_services.service_conversation_flow_analysis.analyse_conversation_task",
        args=[request.model_dump()]
    )
    return {"job_id": task.id}

@router.get("/job-status/{job_id}")
async def get_job_status(
    job_id: str,
    api_key_data: dict = Depends(validate_api_key),
):
    """
    Retrieves the job status and estimated wait time.
    Requires API key authentication via Bearer token.
    """
    result = AsyncResult(job_id, app=celery_app)
    response = {"job_id": job_id, "status": result.status}

    if result.status == "PENDING":
        response["estimated_wait_time"] = get_estimated_wait_time()
    elif result.ready():
        if result.successful():
            response["result"] = result.get()
        elif result.failed():
            response["error"] = str(result.result)

    return response

def get_estimated_wait_time():
    """
    Estimate wait time based on the number of pending tasks.
    """
    inspector = celery_app.control.inspect()
    reserved = inspector.reserved() or {}
    total_waiting = sum(len(tasks) for tasks in reserved.values())
    average_processing_time = 5  # Assume 5 seconds per task
    return total_waiting * average_processing_time
