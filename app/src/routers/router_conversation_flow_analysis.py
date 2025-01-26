from fastapi import FastAPI, APIRouter, HTTPException, Depends, Header
from fastapi_limiter import FastAPILimiter
from fastapi_limiter.depends import RateLimiter
from src.schemas import BaseConversationFlowAnalysisRequest
from src.services.main_services.service_conversation_flow_analysis import base_analyse_conversation
from src.logger.logger import get_logger
from src.config.settings import get_settings
from pymongo import MongoClient
from typing import Annotated

logger = get_logger(__file__)
settings = get_settings()
router = APIRouter()

# MongoDB setup
client = MongoClient(settings.MONGODB_CONNECTION_STRING)
db = client.api_service

# Dependency to verify API key
async def verify_api_key(authorization: Annotated[str, Header()]) -> dict:
    """
    Verifies the API key sent in the Authorization header and retrieves API key data.

    Args:
        authorization (str): The Authorization header containing the API key.

    Returns:
        dict: API key data from the database.

    Raises:
        HTTPException: If the API key is invalid or not found.
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid Authorization header format. Expected 'Bearer <API_KEY>'.")

    api_key = authorization.split(" ")[1]  # Extract the API key
    api_key_data = db.api_keys.find_one({"api_key": api_key})
    if not api_key_data:
        raise HTTPException(status_code=403, detail="Forbidden: Invalid API Key")
    
    return api_key_data

async def check_and_deduct_credits(
    request: BaseConversationFlowAnalysisRequest,
    api_key_data: dict = Depends(verify_api_key),
) -> None:
    """
    Validates if the user has enough credits and deducts the cost for processing the request.

    Args:
        request (BaseConversationFlowAnalysisRequest): The conversation data request.
        api_key_data (dict): The API key data.

    Raises:
        HTTPException: If the user has insufficient credits.
    """
    # Calculate token cost
    token_count = sum(
        len(utterance.content.split())  # Token count per utterance
        for utterances in request.conversation_data.values()
        for utterance in utterances
    )
    cost = token_count * 3

    # Check credits
    if api_key_data["credits"] < cost:
        raise HTTPException(status_code=403, detail="Forbidden: Insufficient credits.")

    # Deduct credits
    db.api_keys.update_one({"api_key": api_key_data["api_key"]}, {"$inc": {"credits": -cost}})
    logger.info(f"Deducted {cost} credits from API key {api_key_data['api_key']}")


@router.post(
    "/base_analyse-conversation-flow",
    dependencies=[Depends(RateLimiter(times=10, seconds=60))],  # Rate limit: 10 requests per minute
)
async def base_analyse_conversation_flow(
    request: BaseConversationFlowAnalysisRequest,
    api_key_data: dict = Depends(check_and_deduct_credits),
):
    """
    Analyzes the conversation flow.

    Args:
        request (BaseConversationFlowAnalysisRequest): The conversation data.
        api_key_data (dict): The API key data (validated and credits deducted).

    Returns:
        JSON: The result of the conversation flow analysis.

    Raises:
        HTTPException: If an internal server error occurs.
    """
    try:
        filtered_conversation_data = {
            conv_id: [
                utterance.model_dump()
                for utterance in utterances
                if request.role == "Any" or utterance.role == request.role
            ]
            for conv_id, utterances in request.conversation_data.items()
        }
        if all(len(utterances) == 0 for utterances in filtered_conversation_data.values()):
            raise HTTPException(
                status_code=400,
                detail=f"No utterances found for role '{request.role}'. Please check the input data and try again."
            )

        del request.conversation_data

        result = await base_analyse_conversation(
            conversation_data=filtered_conversation_data,
            min_clusters=request.min_clusters,
            max_clusters=request.max_clusters,
            top_k_nearest_to_centroid=request.top_k_nearest_to_centroid,
            label_model_name=settings.LABELING_MODEL_NAME,
            embedding_model_name=settings.EMBEDDING_MODEL_NAME
        )
        return result

    except Exception as e:
        logger.error(f"Error occurred in base analyse conversation flow: {e}")
        raise HTTPException(status_code=500, detail="An error occurred while analyzing the conversation flow.")


