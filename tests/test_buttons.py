from telegram_bot.bot import (
    VICECITYAI_DASHBOARD_URL,
    VICECITYAI_DOCS_URL,
    VICECITYAI_SIGNUP_URL,
    vicecityai_links,
)


def test_account_links_are_explicit_https_urls():
    markup = vicecityai_links()
    buttons = [row[0] for row in markup.inline_keyboard]
    assert [button.text for button in buttons] == [
        "🔑 Получить API-ключ",
        "💳 Пополнить баланс",
        "📖 Документация",
    ]
    assert VICECITYAI_SIGNUP_URL.startswith("https://vicecityai.shop/signup?")
    assert "utm_source=telegram" in VICECITYAI_SIGNUP_URL
    assert "promo=START25" in VICECITYAI_SIGNUP_URL
    assert VICECITYAI_DASHBOARD_URL == "https://vicecityai.shop/dashboard"
    assert VICECITYAI_DOCS_URL == "https://vicecityai.shop/docs"
    assert [button.url for button in buttons] == [
        VICECITYAI_SIGNUP_URL,
        VICECITYAI_DASHBOARD_URL,
        VICECITYAI_DOCS_URL,
    ]
