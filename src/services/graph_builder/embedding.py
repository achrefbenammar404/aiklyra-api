from src.logger.logger import get_logger
from typing import List
import openai

logger = get_logger(__file__)


def embed_sentences(sentences: List[str], model : str = "text-embedding-ada-002"):
    """
    This function takes in a list of sentences and returns their embeddings using the OpenAI Ada-002 model.

    :param sentences: List of sentences to be embedded
    :return: List of embeddings for each sentence
    """
    try:
        response = openai.embeddings.create(
            model = model,
            input = sentences
        )
        embeddings = [item.embedding for item in response.data]
        return embeddings
    except Exception as e:
        logger.error(f"Embedding failed: {e}")
        return []
