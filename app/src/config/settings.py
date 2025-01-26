import os
from functools import lru_cache
from pydantic_settings import BaseSettings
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
    AZURE_OPENAI_ENDPOINT : str = None 
    AZURE_OPENAI_API_KEY : str = None 

    # Environment
    ENVIRONMENT: str = "local"


    # MongoDB Connection String
    MONGODB_CONNECTION_STRING: str

    # Models of choice 
    EMBEDDING_MODEL_NAME : str 
    LABELING_MODEL_NAME : str 
    
    
    # Truncate the embedding vector ratio 
    TRUNCATE_DIM_EMBEDDING : float 
    
    # Test Params 
    url_test : str 
    api_key_test : str 
    
    # Initial Credit Offered to an API 
    INIT_CREDIT : str 
    
    # AETHRA_SECURE_KEY for credit system operations 
    AETHRA_SECURE_KEY : str 
    
    # Bacth Size for Embedding
    EMBEDDING_BATCH_SIZE : int = 1024
    class Config:
        env_file = ".env"
        extra = "ignore"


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
