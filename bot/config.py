"""Application configuration loaded from environment variables."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    """Runtime configuration for the bot."""

    telegram_bot_token: str
    openai_api_key: str
    openai_model: str = "gpt-4o"
    openai_base_url: str | None = None
    tv_default_exchange: str = "BINANCE"
    tv_default_screener: str = "crypto"
    tv_default_interval: str = "1h"


def load_config() -> Config:
    """Load configuration from a .env file and the process environment."""
    load_dotenv()
    required = {
        "TELEGRAM_BOT_TOKEN": os.getenv("TELEGRAM_BOT_TOKEN"),
        "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY"),
    }
    missing = [name for name, value in required.items() if not value]
    if missing:
        names = ", ".join(missing)
        raise ValueError(f"Missing required environment variable(s): {names}")

    return Config(
        telegram_bot_token=required["TELEGRAM_BOT_TOKEN"] or "",
        openai_api_key=required["OPENAI_API_KEY"] or "",
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o"),
        openai_base_url=os.getenv("OPENAI_BASE_URL") or None,
        tv_default_exchange=os.getenv("TV_DEFAULT_EXCHANGE", "BINANCE"),
        tv_default_screener=os.getenv("TV_DEFAULT_SCREENER", "crypto"),
        tv_default_interval=os.getenv("TV_DEFAULT_INTERVAL", "1h"),
    )
