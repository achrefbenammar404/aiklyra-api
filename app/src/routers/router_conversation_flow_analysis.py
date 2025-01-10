from fastapi import APIRouter, HTTPException, Depends, Request
from src.schemas import ConversationFlowAnalysisRequestFilterAndReconnect , BaseConversationFlowAnalysisRequest 
from src.services.main_services.service_conversation_flow_analysis import analyse_conversation_filter_and_reconnect , base_analyse_conversation
from src.logger.logger import get_logger
from src.config.settings import get_settings
from pymongo import MongoClient
import json

logger = get_logger(__file__)
settings = get_settings()
router = APIRouter()

# MongoDB setup
client = MongoClient(settings.MONGODB_CONNECTION_STRING)
db = client.api_service

# Dependency to verify API key and calculate credits
async def verify_and_deduct_credits(request: BaseConversationFlowAnalysisRequest, api_key: str):
    # Retrieve API key data
    api_key_data = db.api_keys.find_one({"api_key": api_key})
    if not api_key_data:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    
    # Calculate token cost
    token_count = sum(
        len(utterance.content.split())  # Token count per utterance
        for utterances in request.conversation_data.values()
        for utterance in utterances
    )
    cost = token_count * 3

    # Check if the user has enough credits
    if api_key_data["credits"] < cost:
        raise HTTPException(status_code=403, detail="Insufficient credits")

    # Deduct credits
    db.api_keys.update_one({"api_key": api_key}, {"$inc": {"credits": -cost}})
    logger.info(f"Deducted {cost} credits from API key {api_key}")
    return cost


@router.post("/base_analyse-conversation-flow")
async def base_analyse_conversation_flow(
    request: BaseConversationFlowAnalysisRequest,
    api_key: str = Depends(verify_and_deduct_credits),  
):
    try:
        conversation_data_dict = {
            conv_id: [utterance.model_dump() for utterance in utterances]
            for conv_id, utterances in request.conversation_data.items()
        }
        result = await base_analyse_conversation(
            conversation_data=conversation_data_dict,
            min_clusters=request.min_clusters,
            max_clusters=request.max_clusters,
            top_k_nearest_to_centroid=request.top_k_nearest_to_centroid,
            label_model_name=settings.LABELING_MODEL_NAME,
            embedding_model_name=settings.EMBEDDING_MODEL_NAME
        )
        return result

    except Exception as e:
        logger.error(f"Error occurred in base analyse conversation flow: {e}")
        raise HTTPException(status_code=500, detail=f"Error occurred in Analyse conversation flow: {e}")


@router.post("/analyse-conversation-flow-filter-reconnect")
async def analyse_conversation_flow(
    request: ConversationFlowAnalysisRequestFilterAndReconnect,
    api_key: str = Depends(verify_and_deduct_credits),  
):
    try:
        conversation_data_dict = {
            conv_id: [utterance.model_dump() for utterance in utterances]
            for conv_id, utterances in request.conversation_data.items()
        }
        result = await analyse_conversation_filter_and_reconnect(
            conversation_data=conversation_data_dict,
            min_clusters=request.min_clusters,
            max_clusters=request.max_clusters,
            top_k_nearest_to_centroid=request.top_k_nearest_to_centroid,
            tau=request.tau,
            label_model_name=settings.LABELING_MODEL_NAME,
            embedding_model_name=settings.EMBEDDING_MODEL_NAME
        )
        return result

    except Exception as e:
        logger.error(f"Error occurred in Analyse conversation flow: {e}")
        raise HTTPException(status_code=500, detail=f"Error occurred in Analyse conversation flow: {e}")
