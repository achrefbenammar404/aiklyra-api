import os
from functools import lru_cache
from pydantic_settings import BaseSettings
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv(".env")

class Settings(BaseSettings):
    """
    Settings class for this application.
    Utilizes the BaseSettings from Pydantic for environment variables.
    """
    # Python setup
    PYTHONPATH: str = None

    # Azure OpenAI Credentials
    AZURE_OPENAI_ENDPOINT: str = None
    AZURE_OPENAI_API_KEY: str = None

    # Environment
    ENVIRONMENT: str = "local"

    # MongoDB Connection String
    MONGODB_CONNECTION_STRING: str

    # Models of choice
    EMBEDDING_MODEL_NAME: str
    LABELING_MODEL_NAME: str

    # Truncate the embedding vector ratio
    TRUNCATE_DIM_EMBEDDING: float

    # Test Params
    url_test: str
    api_key_test: str

    # Initial Credit Offered to an API
    INIT_CREDIT: str

    # AETHRA_SECURE_KEY for credit system operations
    AETHRA_SECURE_KEY: str

    # Batch Size for Embedding
    EMBEDDING_BATCH_SIZE: int = 32

    # MongoDB Client
    _mongo_client: MongoClient = None
    
    # Charge Rate   
    charge_rate : float
    
    # Celery Broker URL
    CELERY_BROKER_URL: str = 'http://localhost:6379/0'
    CELERY_RESULT_BACKEND: str = 'redis://localhost:6379/0'

    # CPU CORE COUNT for MiniBatch KMeans
    CPU_CORE_COUNT: int = 4
    class Config:
        env_file = ".env"
        extra = "ignore"

    def get_mongo_client(self) -> MongoClient:
        """
        Returns a singleton MongoDB client.
        Ensures that only one client instance is created and reused across the application.
        """
        if self._mongo_client is None:
            self._mongo_client = MongoClient(self.MONGODB_CONNECTION_STRING)
        return self._mongo_client


@lru_cache(maxsize=None)
def get_settings() -> Settings:
    """
    Function to get and cache settings.
    The settings are cached to avoid repeated disk I/O.
    """
    environment = os.getenv("ENVIRONMENT", "local")

    if environment == "local":
        settings_file = ".env"
    elif environment == "dev":
        settings_file = ".env.dev"
    elif environment == "prod":
        settings_file = ".env.prod"
    else:
        raise ValueError(f"Invalid environment: {environment}")

    # Load settings from the respective .env file
    return Settings(_env_file=settings_file)  # type: ignore
