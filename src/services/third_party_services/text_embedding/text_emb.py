from typing import List, Dict, Any
from abc import ABC, abstractmethod
from src.config.settings import get_settings
from src.logger.logger import get_logger

logger = get_logger(__file__)
settings = get_settings()


class TextEmbeddingModel(ABC):
    def __init__(self, model_name: str, model_provider: str, api_version: str):
        """
        Base class for text embedding models.

        Args:
            model_name (str): The name of the embedding model.
            model_provider (str): The provider or company behind the embedding model.
            api_version (str): The API version used for the embedding model.
        """
        self.model_name = model_name
        self.model_provider = model_provider
        self.client = None
        self.api_version = api_version

    @abstractmethod
    async def generate_embedding(
        self, text: str, normalize: bool = False
    ) -> List[float]:
        """
        Generate an embedding for the given text.

        Args:
            text (str): The input text for which to generate the embedding.
            normalize (bool): A flag to indicate whether to normalize the embedding. Defaults to False.

        Returns:
            List[float]: A list representing the embedding vector.
        """
        pass

    async def get_info(self) -> Dict[str, Any]:
        """
        Retrieve information about the embedding model.

        Returns:
            Dict[str, Any]: A dictionary containing the model name and provider.
        """
        return {
            "model_name": self.model_name,
            "model_provider": self.model_provider,
        }
