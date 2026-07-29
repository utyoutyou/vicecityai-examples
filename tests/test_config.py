import os

import pytest

from telegram_bot.config import DEFAULT_BASE_URL, Settings, validate_base_url


def clear_provider_env(monkeypatch):
    for key in (
        "AI_API_KEY", "AI_BASE_URL", "AI_MODEL",
        "VICECITYAI_API_KEY", "VICECITYAI_BASE_URL", "VICECITYAI_MODEL",
        "TELEGRAM_BOT_TOKEN", "SHOW_VICECITYAI_LINKS",
    ):
        monkeypatch.delenv(key, raising=False)


def test_generic_provider_configuration(monkeypatch):
    clear_provider_env(monkeypatch)
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "123:test")
    monkeypatch.setenv("AI_API_KEY", "external-secret")
    monkeypatch.setenv("AI_BASE_URL", "https://provider.example/openai/v1/")
    monkeypatch.setenv("AI_MODEL", "provider/custom-model")
    monkeypatch.setenv("SHOW_VICECITYAI_LINKS", "false")
    settings = Settings.from_env()
    assert settings.api_key == "external-secret"
    assert settings.base_url == "https://provider.example/openai/v1"
    assert settings.default_model == "provider/custom-model"
    assert settings.show_vicecityai_links is False


def test_legacy_variables_remain_supported(monkeypatch):
    clear_provider_env(monkeypatch)
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "123:test")
    monkeypatch.setenv("VICECITYAI_API_KEY", "legacy-key")
    settings = Settings.from_env()
    assert settings.api_key == "legacy-key"
    assert settings.base_url == DEFAULT_BASE_URL


@pytest.mark.parametrize("url", [
    "ftp://provider.example/v1",
    "http://provider.example/v1",
    "https://user:pass@provider.example/v1",
    "not-a-url",
])
def test_rejects_unsafe_provider_urls(url):
    with pytest.raises(RuntimeError):
        validate_base_url(url)


def test_allows_local_http_for_development():
    assert validate_base_url("http://localhost:11434/v1/") == "http://localhost:11434/v1"
