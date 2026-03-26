from __future__ import annotations

from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AGGREGATOR_", env_file=".env")

    debug: bool = False
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    cache_ttl_seconds: float = 300.0
    fetch_timeout_seconds: float = 15.0
    max_concurrent_fetches: int = 10
    newsapi_key: str | None = None
    reddit_client_id: str | None = None
    reddit_client_secret: str | None = None
    static_files_dir: str | None = None

    # Slack notifications
    slack_webhook_url: str | None = None
    slack_channel: str | None = None
    slack_keywords: list[str] = []
