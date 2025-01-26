from fastapi import APIRouter, HTTPException, Depends, Header
from src.schemas import BaseConversationFlowAnalysisRequest
from src.services.main_services.service_conversation_flow_analysis import base_analyse_conversation
from src.services.api_security.utils import verify_hashed_key
from src.logger.logger import get_logger
from src.config.settings import get_settings
from typing import Annotated

logger = get_logger(__file__)
settings = get_settings()
router = APIRouter()

# MongoDB setup
client = settings.get_mongo_client()
db = client.api_service

# Function to determine the cost
def determine_cost(request: BaseConversationFlowAnalysisRequest) -> int:
    """
    Determines the cost of the operation based on the number of words in the conversations.

    Args:
        request (BaseConversationFlowAnalysisRequest): The request body.

    Returns:
        int: The calculated cost of the operation.
    """
    total_words = sum(
        len(utterance.content.split())
        for conv_id, utterances in request.conversation_data.items()
        for utterance in utterances
    )
    cost = int( (total_words * settings.charge_rate / 1_000_000) * 10 )
    return cost

# Dependency to verify API key and deduct credits
async def verify_and_deduct_credits(
    authorization: Annotated[str, Header()],
    cost: int,
) -> dict:
    """
    Verifies the API key sent in the Authorization header and deducts credits.

    Args:
        authorization (str): The Authorization header containing the API key.
        cost (int): The cost to deduct.

    Returns:
        dict: API key data from the database.

    Raises:
        HTTPException: If the API key is invalid or deduction fails.
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Invalid Authorization header format. Expected 'Bearer <API_KEY>'."
        )

    api_key = authorization.split(" ")[1]  # Extract the API key

    # Fetch all API keys for comparison
    api_keys = list(db.api_keys.find({}))
    for key_data in api_keys:
        if verify_hashed_key(api_key, key_data["api_key"]):
            # Deduct credits
            result = db.api_keys.update_one(
                {"_id": key_data["_id"]},
                {"$inc": {"credits": -cost}}
            )
            if result.matched_count == 0:
                raise HTTPException(status_code=500, detail="Error deducting credits")
            return key_data

    # If no match is found
    raise HTTPException(status_code=403, detail="Forbidden: Invalid API Key")


@router.post("/base_analyse-conversation-flow")
async def base_analyse_conversation_flow(
    request: BaseConversationFlowAnalysisRequest,
    authorization: Annotated[str, Header()],
):
    """
    Analyzes the conversation flow.

    Args:
        request (BaseConversationFlowAnalysisRequest): The conversation data.
        authorization (str): The Authorization header containing the API key.

    Returns:
        JSON: The result of the conversation flow analysis.

    Raises:
        HTTPException: If an internal server error occurs.
    """
    try:
        # Determine the cost based on the request body
        cost = determine_cost(request)

        # Verify API key and deduct credits
        api_key_data = await verify_and_deduct_credits(authorization, cost)

        # Filter conversation data based on role
        filtered_conversation_data = {
            conv_id: [
                utterance.model_dump()
                for utterance in utterances
                if request.role == "Any" or utterance.role == request.role
            ]
            for conv_id, utterances in request.conversation_data.items()
        }

        # Check if there are any valid utterances
        if all(len(utterances) == 0 for utterances in filtered_conversation_data.values()):
            raise HTTPException(
                status_code=400,
                detail=f"No utterances found for role '{request.role}'. Please check the input data and try again."
            )

        # Remove conversation_data to avoid duplicating memory usage
        del request.conversation_data

        # Perform conversation flow analysis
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
