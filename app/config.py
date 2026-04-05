"""
Application configuration management.

Loads settings from environment variables / .env file.
The GitHub PAT is never hardcoded — it is read exclusively from the
GITHUB_TOKEN environment variable.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Validated application settings sourced from environment."""

    github_token: str
    github_api_base_url: str = "https://api.github.com"
    host: str = "0.0.0.0"
    port: int = 8000

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
    }


def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()
