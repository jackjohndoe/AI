"""Configuration management for MIDE."""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration class for MIDE settings."""
    
    # API Keys
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    ANTHROPIC_API_KEY: Optional[str] = os.getenv("ANTHROPIC_API_KEY")
    
    # Model Configuration
    DEFAULT_PROVIDER: str = os.getenv("MIDE_PROVIDER", "openai")  # "openai" or "anthropic"
    DEFAULT_MODEL: str = os.getenv("MIDE_MODEL", "gpt-4")
    
    # OpenAI Models
    OPENAI_MODELS = {
        "gpt-4": "gpt-4-turbo-preview",  # Fallback to turbo if gpt-4 not available
        "gpt-4-turbo": "gpt-4-turbo-preview",
        "gpt-3.5": "gpt-3.5-turbo",
        "gpt-3.5-turbo": "gpt-3.5-turbo",
    }
    
    # Anthropic Models
    ANTHROPIC_MODELS = {
        "claude-3-opus": "claude-3-opus-20240229",
        "claude-3-sonnet": "claude-3-sonnet-20240229",
        "claude-3-haiku": "claude-3-haiku-20240307",
    }
    
    # Generation Parameters
    TEMPERATURE: float = float(os.getenv("MIDE_TEMPERATURE", "0.7"))
    MAX_TOKENS: int = int(os.getenv("MIDE_MAX_TOKENS", "2000"))
    
    # Memory Configuration
    MAX_HISTORY_LENGTH: int = int(os.getenv("MIDE_MAX_HISTORY", "50"))
    MEMORY_STORAGE_PATH: str = os.getenv("MIDE_MEMORY_PATH", "mide_memory.json")
    
    # File Upload Configuration
    MAX_FILE_SIZE: int = int(os.getenv("MIDE_MAX_FILE_SIZE", "10485760"))  # 10MB default
    ALLOWED_EXTENSIONS: set = {".txt", ".py", ".js", ".md", ".pdf", ".json", ".csv", ".xml", ".html"}
    
    # Server Configuration
    WEB_HOST: str = os.getenv("MIDE_HOST", os.getenv("HOST", "0.0.0.0"))  # Railway uses 0.0.0.0
    WEB_PORT: int = int(os.getenv("MIDE_PORT", os.getenv("PORT", "5000")))  # Railway provides PORT
    DEBUG: bool = os.getenv("MIDE_DEBUG", "False").lower() == "true"
    
    @classmethod
    def get_model_name(cls, provider: Optional[str] = None) -> str:
        """Get the model name for the specified provider."""
        provider = provider or cls.DEFAULT_PROVIDER
        
        if provider == "openai":
            return cls.OPENAI_MODELS.get(cls.DEFAULT_MODEL, cls.DEFAULT_MODEL)
        elif provider == "anthropic":
            return cls.ANTHROPIC_MODELS.get(cls.DEFAULT_MODEL, cls.DEFAULT_MODEL)
        else:
            return cls.DEFAULT_MODEL
    
    @classmethod
    def validate_api_keys(cls) -> tuple[bool, Optional[str]]:
        """Validate that at least one API key is configured."""
        if cls.DEFAULT_PROVIDER == "openai" and not cls.OPENAI_API_KEY:
            return False, "OPENAI_API_KEY not found in environment variables"
        if cls.DEFAULT_PROVIDER == "anthropic" and not cls.ANTHROPIC_API_KEY:
            return False, "ANTHROPIC_API_KEY not found in environment variables"
        return True, None

