import asyncio
import logging
from collections import defaultdict
from datetime import date

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message
from openai import AsyncOpenAI

from .config import Settings
from .service import ALLOWED_MODELS, ConversationService

router = Router()
service: ConversationService
settings: Settings
DAILY_MESSAGE_LIMIT = 20
daily_usage: dict[tuple[int, str], int] = defaultdict(int)

VICECITYAI_SIGNUP_URL = "https://vicecityai.shop/signup?utm_source=telegram&utm_medium=example_bot&utm_campaign=vicecityai_examples&promo=START25"
VICECITYAI_DASHBOARD_URL = "https://vicecityai.shop/dashboard"
VICECITYAI_DOCS_URL = "https://vicecityai.shop/docs"


def vicecityai_links() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔑 Получить API-ключ", url=VICECITYAI_SIGNUP_URL)],
        [InlineKeyboardButton(text="💳 Пополнить баланс", url=VICECITYAI_DASHBOARD_URL)],
        [InlineKeyboardButton(text="📖 Документация", url=VICECITYAI_DOCS_URL)],
    ])


@router.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer(
        "Привет! Отправь вопрос — я отвечу через настроенный OpenAI-совместимый API.\n\n"
        "/model — текущая модель\n"
        "/model gpt|claude|gemini|полный/model-id — выбрать модель\n"
        "/reset — очистить историю" + ("\n/account — ссылки ViceCityAI" if settings.show_vicecityai_links else ""),
        reply_markup=vicecityai_links() if settings.show_vicecityai_links else None,
    )


@router.message(Command("account"))
async def account(message: Message) -> None:
    if not settings.show_vicecityai_links:
        await message.answer("Ссылки ViceCityAI отключены владельцем этого бота.")
        return
    await message.answer(
        "Управление аккаунтом ViceCityAI:\n"
        "• API-ключ создаётся в Dashboard после регистрации;\n"
        "• баланс пополняется на сайте по СБП, карте РФ или криптовалютой;\n"
        "• бот использует ключ владельца и его баланс.",
        reply_markup=vicecityai_links(),
    )


@router.message(Command("reset"))
async def reset(message: Message) -> None:
    service.reset(message.from_user.id)
    await message.answer("История очищена.")


@router.message(Command("model"))
async def model(message: Message) -> None:
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) == 1:
        aliases = ", ".join(ALLOWED_MODELS)
        await message.answer(f"Текущая модель: {service.get_model(message.from_user.id)}\nКороткие aliases: {aliases}\nМожно указать полный model ID вашего провайдера.")
        return
    try:
        selected = service.set_model(message.from_user.id, parts[1].strip())
        await message.answer(f"Выбрана модель: {selected}. История очищена.")
    except ValueError:
        await message.answer("Некорректное имя модели. Используй короткий alias или полный model ID без пробелов.")


@router.message(F.text)
async def chat(message: Message) -> None:
    usage_key = (message.from_user.id, date.today().isoformat())
    if daily_usage[usage_key] >= DAILY_MESSAGE_LIMIT:
        await message.answer(
            "Дневной тестовый лимит исчерпан. Обратись к владельцу бота или запусти собственный экземпляр с личным API-ключом.",
            reply_markup=vicecityai_links() if settings.show_vicecityai_links else None,
        )
        return
    wait = await message.answer("Думаю…")
    try:
        answer = await service.reply(message.from_user.id, message.text)
        daily_usage[usage_key] += 1
        await wait.edit_text(answer[:4096])
        for offset in range(4096, len(answer), 4096):
            await message.answer(answer[offset : offset + 4096])
    except ValueError as exc:
        await wait.edit_text(str(exc))
    except Exception:
        logging.exception("AI provider request failed")
        await wait.edit_text("Не удалось получить ответ. Попробуй позже или выбери другую модель.")


async def main() -> None:
    global service, settings, DAILY_MESSAGE_LIMIT
    settings = Settings.from_env()
    DAILY_MESSAGE_LIMIT = settings.daily_message_limit
    client = AsyncOpenAI(api_key=settings.api_key, base_url=settings.base_url, max_retries=2)
    service = ConversationService(client, settings.default_model, settings.max_history_messages)
    dispatcher = Dispatcher()
    dispatcher.include_router(router)
    await dispatcher.start_polling(Bot(settings.telegram_token))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
