from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI-Powered Multi-Platform Prospect Discovery API"
    debug: bool = True
    host: str = "0.0.0.0"  # nosec B104 - standard for containerized apps
    port: int = 4000
    cors_origins: list[str] | None = None

    llm_provider: str = "gemini"
    gemini_api_key: str | None = None
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    llm_model: str = "gemini-1.5-flash"

    google_search_api_key: str | None = None
    google_search_cx: str | None = None
    serpapi_key: str | None = None

    twitter_api_key: str | None = None
    twitter_api_secret: str | None = None
    twitter_access_token: str | None = None
    twitter_access_token_secret: str | None = None
    twitter_bearer_token: str | None = None

    linkedin_client_id: str | None = None
    linkedin_client_secret: str | None = None
    linkedin_access_token: str | None = None

    facebook_app_id: str | None = None
    facebook_app_secret: str | None = None
    facebook_access_token: str | None = None
    facebook_page_id: str | None = None

    reddit_client_id: str | None = None
    reddit_client_secret: str | None = None
    reddit_username: str | None = None
    reddit_password: str | None = None
    reddit_user_agent: str | None = None

    telegram_bot_token: str | None = None
    telegram_chat_id: str | None = None

    discord_webhook_url: str | None = None

    mastodon_instance_url: str | None = None
    mastodon_access_token: str | None = None

    bluesky_identifier: str | None = None
    bluesky_password: str | None = None

    youtube_api_key: str | None = None

    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding = "utf-8",
        extra = "ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()