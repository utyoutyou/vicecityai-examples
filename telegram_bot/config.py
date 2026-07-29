from dataclasses import dataclass
import os
from urllib.parse import urlparse

from dotenv import load_dotenv

load_dotenv()

DEFAULT_BASE_URL = "https://vicecityai.shop/v1"
DEFAULT_MODEL = "openai/gpt-5"


def env_value(primary: str, legacy: str, default: str = "") -> str:
    return (os.getenv(primary) or os.getenv(legacy) or default).strip()


def parse_bool(value: str, default: bool = True) -> bool:
    if not value:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def validate_base_url(value: str) -> str:
    clean = value.rstrip("/")
    parsed = urlparse(clean)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise RuntimeError("AI_BASE_URL must be an absolute http(s) URL")
    if parsed.scheme == "http" and parsed.hostname not in {"localhost", "127.0.0.1", "::1"}:
        raise RuntimeError("AI_BASE_URL must use HTTPS (HTTP is allowed only for localhost)")
    if parsed.username or parsed.password or parsed.fragment:
        raise RuntimeError("AI_BASE_URL must not contain credentials or a URL fragment")
    return clean


@dataclass(frozen=True)
class Settings:
    telegram_token: str
    api_key: str
    base_url: str = DEFAULT_BASE_URL
    default_model: str = DEFAULT_MODEL
    max_history_messages: int = 12
    daily_message_limit: int = 20
    show_vicecityai_links: bool = True

    @classmethod
    def from_env(cls) -> "Settings":
        token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
        key = env_value("AI_API_KEY", "VICECITYAI_API_KEY")
        if not token:
            raise RuntimeError("TELEGRAM_BOT_TOKEN is required")
        if not key:
            raise RuntimeError("AI_API_KEY is required")
        history = int(os.getenv("MAX_HISTORY_MESSAGES", "12"))
        limit = int(os.getenv("DAILY_MESSAGE_LIMIT", "20"))
        if not 2 <= history <= 40:
            raise RuntimeError("MAX_HISTORY_MESSAGES must be between 2 and 40")
        if not 1 <= limit <= 10000:
            raise RuntimeError("DAILY_MESSAGE_LIMIT must be between 1 and 10000")
        return cls(
            telegram_token=token,
            api_key=key,
            base_url=validate_base_url(env_value("AI_BASE_URL", "VICECITYAI_BASE_URL", DEFAULT_BASE_URL)),
            default_model=env_value("AI_MODEL", "VICECITYAI_MODEL", DEFAULT_MODEL),
            max_history_messages=history,
            daily_message_limit=limit,
            show_vicecityai_links=parse_bool(os.getenv("SHOW_VICECITYAI_LINKS", "true")),
        )
