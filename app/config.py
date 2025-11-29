"""
Application configuration
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""
    
    # Database
    DATABASE_URL: str = "sqlite:///./groupbuy.db"
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = False
    
    # Aptos
    APTOS_NODE_URL: str = "https://fullnode.mainnet.aptoslabs.com/v1"
    APTOS_FAUCET_URL: Optional[str] = None  # For testnet
    
    # LangChain / AI
    OPENAI_API_KEY: Optional[str] = None
    LANGCHAIN_API_KEY: Optional[str] = None
    LANGCHAIN_TRACING_V2: bool = False
    
    # Group Buying
    MIN_GROUP_SIZE: int = 5  # Minimum users required for group purchase
    DEAL_EXPIRY_HOURS: int = 24  # Hours before deal expires
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

