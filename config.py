"""Configuration management for Bug Bounty Info Fetcher."""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # AI/LLM Configuration
    anthropic_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    google_api_key: Optional[str] = None
    ai_provider: str = "anthropic"  # Options: "anthropic", "openai", "gemini"
    ai_model: str = "claude-3-5-sonnet-20241022"  # Default AI model

    # Request Configuration
    request_timeout: int = 30
    max_retries: int = 3
    user_agent: str = "BugBountyInfoFetcher/1.0"

    # Output Configuration
    output_dir: Path = Path("output")
    template_dir: Path = Path("templates")
    default_template: str = "bug_bounty_template.jinja"

    # Logging
    log_level: str = "INFO"

    # Cache settings
    enable_cache: bool = True
    cache_ttl: int = 3600  # 1 hour

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create output directory if it doesn't exist
        self.output_dir.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
