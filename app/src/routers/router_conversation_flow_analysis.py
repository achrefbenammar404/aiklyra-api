from fastapi import APIRouter, HTTPException, Header
from src.schemas import BaseConversationFlowAnalysisRequest
from src.services.main_services.service_conversation_flow_analysis import base_analyse_conversation
from src.services.api_security.api_key import determine_cost, verify_and_deduct_credits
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
