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

    # Azure GPT-4
    BASE_URL_GPT_FOUR: str
    API_KEY_GPT_FOUR: str
    API_VERSION_GPT_FOUR: str

    # Azure GPT-4o
    BASE_URL_GPT_FOURO: str
    API_KEY_GPT_FOURO: str
    API_VERSION_GPT_FOURO: str

    # GPT-3.5 Turbo Instruct
    BASE_URL_GPT_THREEFIVE_TURBO_INSTRUCT: str
    API_KEY_GPT_THREEFIVE_TURBO_INSTRUCT: str
    API_VERSION_GPT_THREEFIVE_TURBO_INSTRUCT: str

    # LLAMA 3-70B Instruct
    ENDPOINT_LLAMA_THREE_SEVENZEROB_INSTRUCT: str
    API_KEY_LLAMA_THREE_SEVENZEROB_INSTRUCT: str

    # Mistral Nemo
    ENDPOINT_MISTRAL_NEMO: str
    API_KEY_MISTRAL_NEMO: str

    # Phi 3.5 Mini Instruct
    ENDPOINT_PHI_THREEFIVE_MINI_INSTRUCT: str
    API_KEY_PHI_THREEFIVE_MINI_INSTRUCT: str

    # GROQ
    GROQ_API_KEY: str

    # Environment
    ENVIRONMENT: str = "local"

    # Google API Key
    GOOGLE_API_KEY: str

    # OpenAI Embedding Model API Key
    OPENAI_API_KEY: str

    # MongoDB Connection String
    MONGODB_CONNECTION_STRING: str

    class Config:
        env_file = ".env"
        extra = "ignore"


#@lru_cache(maxsize=None)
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
