import os
from functools import lru_cache
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI-Powered Multi-Platform Prospect Discovery API"
    debug: bool = True
    host: str = "0.0.0.0"  # nosec B104 - standard for containerized apps
    port: int = 4000
    cors_origins: Optional[list[str]] = None

    llm_provider: str = "gemini"
    gemini_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    llm_model: str = "gemini-1.5-flash"

    google_search_api_key: Optional[str] = None
    google_search_cx: Optional[str] = None
    serpapi_key: Optional[str] = None

    twitter_api_key: Optional[str] = None
    twitter_api_secret: Optional[str] = None
    twitter_access_token: Optional[str] = None
    twitter_access_token_secret: Optional[str] = None
    twitter_bearer_token: Optional[str] = None

    linkedin_client_id: Optional[str] = None
    linkedin_client_secret: Optional[str] = None
    linkedin_access_token: Optional[str] = None

    facebook_app_id: Optional[str] = None
    facebook_app_secret: Optional[str] = None
    facebook_access_token: Optional[str] = None
    facebook_page_id: Optional[str] = None

    reddit_client_id: Optional[str] = None
    reddit_client_secret: Optional[str] = None
    reddit_username: Optional[str] = None
    reddit_password: Optional[str] = None
    reddit_user_agent: Optional[str] = None

    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None

    discord_webhook_url: Optional[str] = None

    mastodon_instance_url: Optional[str] = None
    mastodon_access_token: Optional[str] = None

    bluesky_identifier: Optional[str] = None
    bluesky_password: Optional[str] = None

    youtube_api_key: Optional[str] = None

    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding = "utf-8",
        extra = "ignore",
    )


@lru_cache()
def get_settings() -> Settings:
    return Settings()