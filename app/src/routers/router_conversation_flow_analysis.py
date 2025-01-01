from fastapi import APIRouter , HTTPException
from src.schemas import ConversationFlowAnalysisRequest
from src.services.main_services.service_conversation_flow_analysis import analyse_conversation
from src.logger.logger import get_logger
from src.config.settings import get_settings
import json 

logger = get_logger(__file__)
settings = get_settings()
router = APIRouter()

@router.post("/analyse-conversation-flow")
async def analyse_conversation_flow(request: ConversationFlowAnalysisRequest):
    try:
        conversation_data_dict = {
            conv_id: [utterance.model_dump() for utterance in utterances]
            for conv_id, utterances in request.conversation_data.items()
        }
        result =  await analyse_conversation(
            conversation_data=conversation_data_dict,
            min_clusters=request.min_clusters,
            max_clusters=request.max_clusters,
            embedding_model = request.embedding_model ,
            top_k_nearest_to_centroid = request.top_k_nearest_to_centroid ,
            tau = request.tau 
        )
        return result

    except Exception as e:
        logger.error(f"Error occurred in Analyse conversation flow: {e}")
        raise HTTPException(status_code=500, detail=f"Error occurred in Analyse conversation flow: {e}")


