from fastapi import APIRouter, HTTPException, Header, Depends
from celery.result import AsyncResult
from src.celery_app import celery_app
from src.schemas import BaseConversationFlowAnalysisRequest
from src.schemas.schema_response_analyse import JobSubmissionResponse, JobStatusResponse
from typing import Annotated
from src.logger.logger import get_logger
from src.services.api_security.api_key import determine_cost, verify_and_deduct_credits


router = APIRouter()
logger = get_logger(__file__)



@router.post("/analyse-conversation", response_model=JobSubmissionResponse)
async def submit_conversation(
    request: BaseConversationFlowAnalysisRequest,
    authorization: Annotated[str, Header()] = None ,
):
    """
    Enqueues a conversation analysis job and returns a job ID.
    Requires API key authentication via Bearer token for size of dataset > 100.
    """
    if authorization :
        cost = determine_cost(request)
        api_key_data = await verify_and_deduct_credits(authorization, cost) 
       
    request_dict = request.model_dump()
    
    if request.role != "Any" :
        filtered_conversation_data = {
            conv_id: [
                utterance.model_dump()
                for utterance in utterances
                if request.role == "Any" or utterance.role == request.role
            ]
            for conv_id, utterances in request.conversation_data.items()
        }
    else  :
        filtered_conversation_data = request.conversation_data

    if all(len(utterances) == 0 for utterances in filtered_conversation_data.values()):
        raise HTTPException(
            status_code=400,
            detail=f"No utterances found for role '{request.role}'. Please check the input data and try again."
        )
    if len(filtered_conversation_data) > 100 and not authorization:
        raise HTTPException(
            status_code=400,
            detail="The maximum number of conversations that can be analysed in a single request without authorization is 100."
        )        
    if len(filtered_conversation_data) == 0 :
        raise HTTPException(
            status_code=400,
            detail=f"The input data filtered by (role = {request.role})is empty."
        )
    
    task = celery_app.send_task(
        "src.services.main_services.service_conversation_flow_analysis.analyse_conversation_task",
        args=[request_dict]  ,
        queue="analysis-requests-queue"
    )
    return JobSubmissionResponse(job_id=task.id)


@router.get("/job-status/{job_id}", response_model=JobStatusResponse)
async def get_job_status(
    job_id: str,
):
    """
    Retrieves the job status and estimated wait time.
    Requires API key authentication via Bearer token.
    """
    result = AsyncResult(job_id, app=celery_app)
    response_data = {
        "job_id": job_id,
        "status": result.status,
        "estimated_wait_time": None,
        "result": None,
        "error": None
    }

    if result.status == "PENDING":
        response_data["estimated_wait_time"] = get_estimated_wait_time()
    elif result.ready():
        if result.successful():
            response_data["result"] = result.get()
        elif result.failed():
            response_data["error"] = str(result.result)

    return JobStatusResponse(**response_data)

def get_estimated_wait_time():
    """
    Estimate wait time based on the number of pending tasks.
    """
    inspector = celery_app.control.inspect()
    reserved = inspector.reserved() or {}
    total_waiting = sum(len(tasks) for tasks in reserved.values())
    average_processing_time = 5  
    return total_waiting * average_processing_time