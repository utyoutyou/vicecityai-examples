from collections import defaultdict
from typing import Protocol


ALLOWED_MODELS = {
    "gpt": "openai/gpt-5",
    "claude": "anthropic/claude-sonnet-5",
    "gemini": "google/gemini-3.5-flash",
}
SYSTEM_PROMPT = "Ты полезный ассистент. Отвечай на языке пользователя, ясно и по существу."


class ChatClient(Protocol):
    class chat: ...


class ConversationService:
    def __init__(self, client: ChatClient, default_model: str, max_history_messages: int = 12):
        self.client = client
        self.default_model = default_model
        self.max_history_messages = max_history_messages
        self.histories: dict[int, list[dict[str, str]]] = defaultdict(list)
        self.models: dict[int, str] = {}

    def reset(self, user_id: int) -> None:
        self.histories.pop(user_id, None)

    def set_model(self, user_id: int, name: str) -> str:
        clean = name.strip()
        if not clean or len(clean) > 200 or any(char.isspace() for char in clean):
            raise ValueError("Invalid model name")
        model = ALLOWED_MODELS.get(clean.lower(), clean)
        self.models[user_id] = model
        self.reset(user_id)
        return model

    def get_model(self, user_id: int) -> str:
        return self.models.get(user_id, self.default_model)

    async def reply(self, user_id: int, text: str) -> str:
        clean = text.strip()
        if not clean:
            raise ValueError("Message is empty")
        if len(clean) > 8000:
            raise ValueError("Message is too long (max 8000 characters)")

        history = self.histories[user_id]
        history.append({"role": "user", "content": clean})
        history[:] = history[-self.max_history_messages :]
        messages = [{"role": "system", "content": SYSTEM_PROMPT}, *history]

        try:
            response = await self.client.chat.completions.create(
                model=self.get_model(user_id),
                messages=messages,
                timeout=60,
            )
            answer = (response.choices[0].message.content or "").strip()
            if not answer:
                raise RuntimeError("The model returned an empty answer")
        except Exception:
            history.pop()
            raise

        history.append({"role": "assistant", "content": answer})
        history[:] = history[-self.max_history_messages :]
        return answer
