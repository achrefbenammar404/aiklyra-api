from src.services.third_party_services.text_embedding import TextEmbeddingModel , EmbedderCollection
from src.services.third_party_services.llms import LLM , CollectionLLM
from src.services.graph_builder.convset_handler import ConvSetHandler
from src.services.graph_builder.graph_builder import GraphManager
from src.logger.logger import get_logger
from src.celery_app import celery_app
from typing import List , Dict  




logger = get_logger(__file__)

@celery_app.task(bind=True, max_retries=3)
def analyse_conversation_task(
    self, 
    conversation_data : List[List[Dict]] ,
    min_clusters : int = 10 , 
    max_clusters : int = 15 , 
    embedding_model_name : str  = "text-embedding-ada-002" , 
    label_model_name : str = "gpt-4o",
    top_k_nearest_to_centroid : int = 7):
    """
    Celery task to process conversation data asynchronously.
    """
    try:
        result = base_analyse_conversation(
            conversation_data = conversation_data,
            min_clusters = min_clusters,
            max_clusters = max_clusters,
            embedding_model_name = embedding_model_name,
            label_model_name = label_model_name,
            top_k_nearest_to_centroid = top_k_nearest_to_centroid
        )
        return result
    except Exception as exc:
        self.retry(exc=exc)
        
        
        
async def base_analyse_conversation(
        conversation_data : List[List[Dict]] ,
        min_clusters : int = 10 , 
        max_clusters : int = 15 , 
        embedding_model_name : str  = "text-embedding-ada-002" , 
        label_model_name : str = "gpt-4o",
        top_k_nearest_to_centroid : int = 7 , 
    ):
    
    try : 
        llm : LLM = CollectionLLM.llm_collection[label_model_name]
        embedder : TextEmbeddingModel = EmbedderCollection.embedder_collection[embedding_model_name]
    except KeyError as e : 
        logger.error(f"Error occured in base analyse conversation: {e}")
        return 
    input_data_manager = ConvSetHandler(conversation_data=conversation_data)

    await input_data_manager.calculate_embeddings(embedder)

    await input_data_manager.cluster_embeddings(
        min_clusters=min_clusters, 
        max_clusters=max_clusters , 
        top_k = top_k_nearest_to_centroid , 
        llm = llm
    )

    graph_manager = GraphManager(input_data_manager=input_data_manager , min_weight = 0)

    transition_matrix = await graph_manager.calculate_transition_matrix()

    return {
            "transition_matrix" : transition_matrix.tolist(),
            "intent_by_cluster" : graph_manager.intent_by_cluster
        }

