from src.services.third_party_services.text_embedding.text_emb import TextEmbeddingModel
from src.services.third_party_services.text_embedding.azure_openai_emb import AzureOpenAIEmbedder
from typing import Dict
from src.config.settings import get_settings
from src.logger.logger import get_logger

logger = get_logger(__file__)
settings = get_settings()


class EmbedderCollection:
    """
    A collection of text embedder instances for various models and configurations.
    """
    embedder_collection: Dict[str, TextEmbeddingModel] = {
        # -------AZURE-HOSTED EMBEDDERS-------- #
        "text-embedding-3-large": AzureOpenAIEmbedder(
            model_name="text-embedding-3-large",
            api_version="2023-05-15"
        ),
        "text-embedding-ada-002" : AzureOpenAIEmbedder(
            model_name="text-embedding-ada-002",
            api_version="2023-05-15"
        ),
        "text-embedding-3-small" : AzureOpenAIEmbedder(
            model_name="text-embedding-3-small",
            api_version="2023-05-15"
        ),
    }
