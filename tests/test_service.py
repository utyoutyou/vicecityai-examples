from types import SimpleNamespace

import pytest

from telegram_bot.service import ConversationService


class FakeCompletions:
    def __init__(self):
        self.calls = []

    async def create(self, **kwargs):
        self.calls.append(kwargs)
        text = kwargs["messages"][-1]["content"]
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=f"Ответ: {text}"))])


class FakeClient:
    def __init__(self):
        completions = FakeCompletions()
        self.chat = SimpleNamespace(completions=completions)


@pytest.mark.asyncio
async def test_reply_keeps_bounded_history():
    client = FakeClient()
    service = ConversationService(client, "openai/gpt-5", max_history_messages=4)
    for text in ["один", "два", "три"]:
        assert await service.reply(7, text) == f"Ответ: {text}"
    assert len(service.histories[7]) == 4
    assert client.chat.completions.calls[-1]["model"] == "openai/gpt-5"
    assert client.chat.completions.calls[-1]["timeout"] == 60


def test_model_switch_resets_history():
    service = ConversationService(FakeClient(), "openai/gpt-5")
    service.histories[1] = [{"role": "user", "content": "old"}]
    assert service.set_model(1, "claude") == "anthropic/claude-sonnet-5"
    assert service.histories.get(1) is None
    assert service.set_model(1, "external/custom-model") == "external/custom-model"


def test_rejects_invalid_custom_model_name():
    service = ConversationService(FakeClient(), "openai/gpt-5")
    with pytest.raises(ValueError):
        service.set_model(1, "invalid model with spaces")


@pytest.mark.asyncio
async def test_rejects_overlong_message():
    service = ConversationService(FakeClient(), "openai/gpt-5")
    with pytest.raises(ValueError, match="too long"):
        await service.reply(1, "x" * 8001)
