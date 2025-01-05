from src.services.third_party_services.llms import CollectionLLM , LLM
from src.services.third_party_services.text_embedding import TextEmbeddingModel
from src.services.graph_builder.conversations import Utterance , Conversation
from src.config.settings import get_settings
from sklearn.metrics import silhouette_score
from src.logger.logger import get_logger
from scipy.spatial.distance import cdist
from typing import List, Dict, Optional
from sklearn.cluster import KMeans
import numpy as np
import asyncio
import uuid
import json 

# Configure settings and logger
settings = get_settings()
logger = get_logger(__file__)


class ConvSetHandler:
    """
    Manages multiple conversations, allowing for efficient storage and retrieval,
    embedding clustering, and intent extraction.
    """

    def __init__(self, conversation_data: Dict[str, List[Dict[str, str]]]):
        self.conversations: List[Conversation] = [Conversation(conversation) for conversation in conversation_data.values()]
        self.conversation_index: Dict[uuid.UUID, Conversation] = {conversation.id: conversation for conversation in self.conversations}
        self.intent_by_cluster_id: Dict[int, str] = {}  # Initialize intent dictionary

    def get_conversation_by_id(self, conversation_id: uuid.UUID) -> Optional[Conversation]:
        return self.conversation_index.get(conversation_id)

    async def calculate_embeddings(self , model : TextEmbeddingModel ):
        """
        Calculates embeddings for each utterance in all conversations using batch embedding requests.
        """
        # Collect utterances without embeddings
        utterances_to_embed = [
            utterance for conversation in self.conversations for utterance in conversation.utterances if utterance.embedding is None
        ]
        
        # If there are utterances to process
        if utterances_to_embed:
            sentences = [str(utterance) for utterance in utterances_to_embed]
            embeddings_tasks = [model.generate_embedding(text=sentence) for sentence in sentences]
            embeddings = await asyncio.gather(*embeddings_tasks)

            # Assign embeddings back to utterances
            for utterance, embedding in zip(utterances_to_embed, embeddings):
                utterance.embedding = embedding
                logger.info(f"Embedding calculated for Utterance ID {utterance.id}")
        else:
            logger.info("No new utterances to embed.")

    async def cluster_embeddings(self, llm : LLM , min_clusters: int = 2, max_clusters: int = 10, top_k: int = 5 ):
        """
        Clusters embeddings, identifies intents for each cluster by extracting top-K closest utterances, 
        and assigns the common intent to each cluster.

        Args:
            min_clusters (int): Minimum number of clusters to evaluate.
            max_clusters (int): Maximum number of clusters to evaluate.
            top_k (int): Number of closest utterances to consider for intent extraction per cluster.
        """
        utterances = []
        embeddings = []
        for conversation in self.conversations:
            for utterance in conversation.utterances:
                if utterance.embedding is not None:
                    embeddings.append(utterance.embedding)
                    utterances.append(utterance)

        if not embeddings:
            logger.error("No embeddings found. Please calculate embeddings before clustering.")
            return

        # Check if we have enough samples
        n_samples = len(embeddings)
        if n_samples < min_clusters:
            logger.error("Not enough samples to perform clustering.")
            return

        # Adjust max_clusters to be less than n_samples
        max_clusters = min(n_samples - 1, max_clusters)

        embeddings_array = np.array(embeddings)
        
        # Determine optimal number of clusters using Silhouette Score
        best_num_clusters = min_clusters
        best_score = -1
        for n_clusters in range(min_clusters, max_clusters + 1):
            kmeans = KMeans(n_clusters=n_clusters, random_state=42)
            cluster_labels = kmeans.fit_predict(embeddings_array)
            if n_clusters > 1:
                score = silhouette_score(embeddings_array, cluster_labels)
                logger.info(f"Silhouette Score for {n_clusters} clusters: {score}")

                if score > best_score:
                    best_score = score
                    best_num_clusters = n_clusters

        # Final clustering with optimal number of clusters
        kmeans = KMeans(n_clusters=best_num_clusters, random_state=42)
        final_cluster_ids = kmeans.fit_predict(embeddings_array)
        cluster_centers = kmeans.cluster_centers_
        intent_extraction_tasks = []
        # Assign cluster IDs and determine intents for each cluster
        for cluster_id in range(best_num_clusters):
            cluster_utterances = [
                utterance for utterance, label in zip(utterances, final_cluster_ids) if label == cluster_id
            ]
            cluster_embeddings = np.array([utterance.embedding for utterance in cluster_utterances])
            center = cluster_centers[cluster_id]
            distances = cdist(cluster_embeddings, [center], metric='cosine').flatten()
            top_k_indices = np.argsort(distances)[:top_k]
            top_k_utterances = [cluster_utterances[i] for i in top_k_indices]
            
            # Extract intent for the cluster using the LLM
            intent_extraction_tasks.append(self._extract_intent_from_utterances(top_k_utterances , llm)) 
        intents = await asyncio.gather(*intent_extraction_tasks)
        for cluster_id in range(best_num_clusters):
            cluster_utterances = [
                utterance for utterance, label in zip(utterances, final_cluster_ids) if label == cluster_id
            ]
            self.intent_by_cluster_id[cluster_id] = intents[cluster_id]
            for utterance in cluster_utterances:
                utterance.cluster_id = cluster_id
            logger.info(f"Intent for cluster {cluster_id}: {intents[cluster_id]}")

        logger.info(f"Optimal number of clusters determined by Silhouette Score: {best_num_clusters}")

    async def _extract_intent_from_utterances(self, utterances: List[Utterance], model: LLM) -> str:
        """
        Extracts a common intent from a list of top-K utterances in a cluster by calling the LLM.

        Args:
            utterances (List[Utterance]): List of Utterance instances to analyze for intent.
            model (str): The model ID for intent extraction.

        Returns:
            str: The common intent extracted from the given utterances.
        """
        try:
            prompt = f"you will be given some utterances from a conversation between a customer support agent and clients from a specific company. you need to extract the intent of these utterances, your output is a simple short phrase describing the common overall intent of these utterances , replace any proper name or specification with the category of the object (for example when given the name Alice , you replace it with 'Customer Name'): \n"
            for idx , utterance in enumerate(utterances):
                prompt += "- " + str(utterance) + "\n"
            messages=[
                {"role": "system", "content": "You are an AI agent specializing in intent and motive recoginition , you will be given utterances of a customer support agent from conversations with clients designed to output JSON."},
                {"role": "user", "content": prompt}
            ]
            response = ""
            async for part in model.get_response(messages=messages, stream=False):
                response += part    
            response_dict = process_llm_json_response(response)

            try : 
                return response_dict["intent"]
            except Exception as e : 
                print(f"error reading completion response")
                return response 
            
        except Exception as e:
            logger.error(f"Error in intent extraction: {e}")
            return ""



def process_llm_json_response(response: str) -> dict:
    """
    Processes an LLM response containing JSON and returns it as a Python dictionary.

    Args:
        response (str): The response from the LLM, expected to be a JSON-like string enclosed in markdown-style code blocks.

    Returns:
        dict: The parsed JSON data as a Python dictionary.

    Raises:
        ValueError: If the response is not a valid JSON or doesn't match the expected format.
    """
    try:
        # Strip markdown code block markers (```json\n...\n```)
        if response.startswith("```json") and response.endswith("```"):
            json_content = response.strip("```json").strip("```").strip()
        else:
            json_content = response.strip()

        # Parse the JSON string into a Python dictionary
        parsed_data = json.loads(json_content)
        return parsed_data
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to decode JSON from LLM response: {e}")
    except Exception as e:
        raise ValueError(f"An error occurred while processing the LLM response: {e}")
