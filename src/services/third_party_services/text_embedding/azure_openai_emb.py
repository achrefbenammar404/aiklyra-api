from src.services.third_party_services.text_embedding.text_emb import TextEmbeddingModel
from typing import List, Dict, Any
from openai import AsyncAzureOpenAI
from src.config.settings import get_settings
from src.logger.logger import get_logger
from src.services.third_party_services.exponential_backoff import exponential_backoff

logger = get_logger(__file__)
settings = get_settings()


class AzureOpenAIEmbedder(TextEmbeddingModel):
    def __init__(self, model_name: str, api_version: str, model_provider: str = "azure"):
        """
        Azure OpenAI Embedder for generating text embeddings.

        Args:
            model_name (str): The name of the embedding model.
            api_version (str): The API version of the Azure OpenAI endpoint.
            model_provider (str): The provider of the model. Defaults to "azure".
        """
        self.truncate_ratio = settings.TRUNCATE_DIM_EMBEDDING
        super().__init__(model_name, model_provider, api_version)
        self.client = AsyncAzureOpenAI(
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            api_key=settings.AZURE_OPENAI_API_KEY,
            api_version=api_version
        )
        
    @exponential_backoff(retries=10, backoff_in_seconds=2, max_backoff=16)
    async def generate_embedding(self, text: str, normalize: bool = False) -> List[float]:
        """
        Generate embeddings for a given text using Azure OpenAI.

        Args:
            text (str): The input text for embedding.
            normalize (bool): Whether to normalize the embedding vector. Defaults to False.

        Returns:
            List[float]: The embedding vector.
        """
        response = await self.client.embeddings.create(
            model=self.model_name,
            input=text
        )
        embedding = response.data[0].embedding
        
        # Truncate based on class attribute `self.truncate`
        if hasattr(self, "truncate_ratio") and 0 < self.truncate_ratio <= 1:
            truncate_to = int(len(embedding) * self.truncate_ratio)
            embedding = embedding[:truncate_to]
        
        if normalize:
            norm = sum(x**2 for x in embedding) ** 0.5
            embedding = [x / norm for x in embedding]
        
        return embedding
    @exponential_backoff(retries=10, backoff_in_seconds=2, max_backoff=16)
    async def batch_generate_embeddings(self, texts: List[str], normalize: bool = False) -> List[List[float]]:
        """
        Generate embeddings for a batch of texts using Azure OpenAI.

        Args:
            texts (List[str]): The list of input texts for embedding.
            normalize (bool): Whether to normalize the embedding vectors. Defaults to False.

        Returns:
            List[List[float]]: A list of embedding vectors.
        """
        response = await self.client.embeddings.create(
            model=self.model_name,
            input=texts
        )
        embeddings = [data.embedding for data in response.data]

        # Truncate and normalize embeddings
        if hasattr(self, "truncate_ratio") and 0 < self.truncate_ratio <= 1:
            truncate_to = int(len(embeddings[0]) * self.truncate_ratio)
            embeddings = [embedding[:truncate_to] for embedding in embeddings]
        
        if normalize:
            normalized_embeddings = []
            for embedding in embeddings:
                norm = sum(x**2 for x in embedding) ** 0.5
                normalized_embeddings.append([x / norm for x in embedding])
            embeddings = normalized_embeddings

        return embeddings


    async def get_info(self) -> Dict[str, Any]:
        """
        Retrieve information about the Azure OpenAI embedding model.

        Returns:
            Dict[str, Any]: A dictionary containing the model name, provider, and API version.
        """
        return {
            "model_name": self.model_name,
            "model_provider": self.model_provider,
            "api_version": self.api_version,
        }
