import os
from typing import Optional, List

from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()


class Settings(BaseSettings):
    # MongoDB Configuration
    MONGODB_URL: str = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
    DATABASE_NAME: str = os.getenv("DATABASE_NAME", "document_processor")
    COLLECTION_NAME: str = os.getenv("COLLECTION_NAME", "DocumentEmbedding")

    # OpenAI Configuration
    # OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    # EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    # CHAT_MODEL: str = os.getenv("CHAT_MODEL", "gpt-3.5-turbo")

    # GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    # EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "models/embedding-001")
    # CHAT_MODEL: str = os.getenv("CHAT_MODEL", "gemini-2.5-flash")

    # OpenAI Configuration (Choose one: Azure or Regular OpenAI)
    USE_AZURE_OPENAI: bool = False

    # Regular OpenAI Configuration
    OPENAI_API_KEY: Optional[str] = None
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    CHAT_MODEL: str = "gpt-4o-mini"

    # Azure OpenAI Configuration
    AZURE_OPENAI_API_KEY: Optional[str] = None
    AZURE_OPENAI_ENDPOINT: Optional[str] = None  # e.g., "https://your-resource.openai.azure.com/"
    AZURE_OPENAI_API_VERSION: str = "2024-02-15-preview"
    AZURE_EMBEDDING_DEPLOYMENT_NAME: Optional[str] = None  # Your embedding deployment name
    AZURE_CHAT_DEPLOYMENT_NAME: Optional[str] = None  # Your chat deployment name
    AZURE_EMBEDDING_MODEL_NAME: str = "text-embedding-3-small"  # Actual model name for dimension mapping

    # File Upload Configuration
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", "52428800"))  # 50MB
    ALLOWED_EXTENSIONS: list = [".pdf", ".doc", ".docx", ".txt"]

    # Chunking Configuration
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "1000"))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "100"))

    # Vector Search Configuration
    VECTOR_INDEX_NAME: str = os.getenv("VECTOR_INDEX_NAME", "vector_index")
    TOP_K_RESULTS: int = int(os.getenv("TOP_K_RESULTS", "5"))

    # Server Configuration
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = os.getenv("PORT", "8000")
    DEBUG: bool = os.getenv("DEBUG", False)

    # Rate Limiting
    OPENAI_RPM_LIMIT: int = 500  # Requests per minute
    OPENAI_TPM_LIMIT: int = 200000  # Tokens per minute

    # Logging Configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: Optional[str] = os.getenv("LOG_FILE", "app.log")

    cors_origins: List[str] = ["*"]

    class Config:
        env_file = ".env"


settings = Settings()