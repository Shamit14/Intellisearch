from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Annotated
from pathlib import Path


ENV_FILE = Path(__file__).parent.parent.parent / ".env"


class Settings(BaseSettings):
    # App
    APP_NAME: Annotated[str, Field(default="IntelliSearch", description="Application name")]
    DEBUG: Annotated[bool, Field(default=False, description="Debug mode")]

    # JWT
    SECRET_KEY: Annotated[SecretStr, Field(..., description="JWT secret key")]
    ALGORITHM: Annotated[str, Field(default="HS256", description="JWT algorithm")]
    ACCESS_TOKEN_EXPIRE_MINUTES: Annotated[int, Field(default=30, gt=0, description="JWT expiry in minutes")]

    # Firecrawl
    FIRECRAWL_API_KEY: Annotated[SecretStr, Field(..., description="Firecrawl API key")]

    # LM Studio
    LM_STUDIO_BASE_URL: Annotated[str, Field(..., description="LM Studio local server URL")]
    LM_STUDIO_MODEL: Annotated[str, Field(..., description="Local model name")]

    # ChromaDB
    CHROMA_COLLECTION_NAME: Annotated[str, Field(default="intellisearch", description="ChromaDB collection name")]
    CHROMA_PERSIST_DIR: Annotated[str, Field(default="./ingestion/chroma_store", description="ChromaDB persist directory")]

    model_config = {
        "env_file": str(ENV_FILE),
        "case_sensitive": True,
        "env_file_encoding": "utf-8"
    }


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()