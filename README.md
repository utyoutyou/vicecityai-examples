# Universal Telegram AI Bot + n8n

Готовый Telegram-бот для **любого OpenAI-совместимого API**. По умолчанию в примерах указан ViceCityAI, но владелец может задать свой endpoint, API-ключ и model ID.

> Репозиторий создан командой ViceCityAI. Ссылки на ViceCityAI обозначены явно и отключаются через `SHOW_VICECITYAI_LINKS=false`. ViceCityAI — отдельный API-шлюз, а не официальный сайт OpenAI, Anthropic или Google.

## Что внутри

- `telegram_bot/` — Python + aiogram 3;
- `n8n/telegram-ai-bot.json` — импортируемый n8n workflow;
- произвольные `AI_BASE_URL`, `AI_API_KEY`, `AI_MODEL`;
- `/model` для смены model ID;
- ограниченная история, длина входа и дневной лимит;
- таймауты, retry и обработка ошибок;
- секреты только в `.env` или n8n Credentials.

## Как это работает

```text
Пользователь Telegram
        ↓
Ваш Telegram-бот
        ↓
Указанный вами OpenAI-compatible endpoint
        ↓
Модель выбранного провайдера
```

Владелец бота оплачивает запросы тому провайдеру, чей ключ он установил.

## Быстрый запуск

### 1. Telegram-токен

Создайте бота у [@BotFather](https://t.me/BotFather) и сохраните токен.

### 2. Установка

```bash
git clone https://github.com/utyoutyou/vicecityai-examples.git
cd vicecityai-examples
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

### 3. Выбор провайдера

#### ViceCityAI — настройка по умолчанию

Получить ключ: [vicecityai.shop/signup](https://vicecityai.shop/signup?utm_source=github&utm_medium=repository&utm_campaign=vicecityai_examples&promo=START25)

```env
TELEGRAM_BOT_TOKEN=токен_от_BotFather
AI_API_KEY=ваш_ключ_ViceCityAI
AI_BASE_URL=https://vicecityai.shop/v1
AI_MODEL=openai/gpt-5
SHOW_VICECITYAI_LINKS=true
```

#### Любой другой OpenAI-совместимый провайдер

```env
TELEGRAM_BOT_TOKEN=токен_от_BotFather
AI_API_KEY=ключ_вашего_провайдера
AI_BASE_URL=https://адрес-провайдера.example/v1
AI_MODEL=model-id-из-документации-провайдера
SHOW_VICECITYAI_LINKS=false
```

Важно:

- endpoint должен поддерживать формат OpenAI Chat Completions;
- используйте model ID из документации выбранного провайдера;
- HTTPS обязателен, кроме локального `http://localhost`;
- некоторые «OpenAI-compatible» сервисы совместимы не полностью.

Старые переменные `VICECITYAI_API_KEY`, `VICECITYAI_BASE_URL` и `VICECITYAI_MODEL` пока поддерживаются как aliases, но новые проекты должны использовать `AI_*`.

### 4. Запуск

```bash
python -m telegram_bot.bot
```

Команды:

- `/model` — текущая модель;
- `/model gpt`, `/model claude`, `/model gemini` — короткие aliases ViceCityAI;
- `/model gpt-4.1-mini` — произвольный model ID;
- `/model provider/model-name` — model ID со slash;
- `/reset` — очистить историю;
- `/account` — ссылки ViceCityAI, если они включены.

## Ссылки ViceCityAI

При `SHOW_VICECITYAI_LINKS=true` команды `/start` и `/account` показывают:

- получить API-ключ;
- пополнить баланс;
- документацию.

При `SHOW_VICECITYAI_LINKS=false` эти кнопки и реклама не показываются. Это полезно, если владелец выбрал другой endpoint.

Кнопка пополнения только открывает официальный сайт. Платёжные секреты в коде не хранятся.

## n8n

1. Импортируйте `n8n/telegram-ai-bot.json`.
2. Откройте узел **Provider Config**.
3. Укажите:
   - `baseUrl` — по умолчанию `https://vicecityai.shop/v1`;
   - `model` — по умолчанию `openai/gpt-5`.
4. Создайте Telegram credential.
5. Создайте **Header Auth** credential:
   - Name: `Authorization`
   - Value: `Bearer ваш_API_ключ`
6. Назначьте credentials узлам и активируйте workflow.

API-ключ намеренно отсутствует в JSON.

## Прямой запрос к ViceCityAI

```bash
curl https://vicecityai.shop/v1/chat/completions \
  -H "Authorization: Bearer $AI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"openai/gpt-5","messages":[{"role":"user","content":"Привет!"}]}'
```

Для другого провайдера замените URL, ключ и model ID.

## Безопасность

- Никогда не коммитьте `.env`.
- Не вставляйте ключ в браузер, Mini App или мобильное приложение.
- Не присылайте ключ пользователю в Telegram-сообщении.
- Для публичного бота используйте rate limiting и контролируйте расходы.
- Не принимайте произвольный endpoint от конечного пользователя: endpoint задаёт владелец сервера в `.env`.
- Перед использованием стороннего провайдера изучите его правила хранения данных и платежей.

## Тесты

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Ссылки ViceCityAI

- [Получить API-ключ](https://vicecityai.shop/signup?utm_source=github&utm_medium=repository&utm_campaign=vicecityai_examples&promo=START25)
- [Пополнить баланс](https://vicecityai.shop/dashboard)
- [Документация](https://vicecityai.shop/docs)
- [Статус](https://vicecityai.shop/status)
- [Поддержка](https://t.me/vicecityai_support_bot)

## Лицензия

MIT — см. `LICENSE`.
