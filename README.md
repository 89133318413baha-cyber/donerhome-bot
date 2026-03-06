# DonerHome Push Notification Bot

Telegram-бот для отправки push-уведомлений пользователям приложения DonerHome.

## Возможности

- **Уведомления по расписанию** — промо-акции, обеденные скидки, выходные спецпредложения
- **Уведомления по событиям** — HTTP API для отправки уведомлений из вашего бэкенда (статус заказа, доставка и т.д.)
- **Управление подпиской** — пользователи могут подписаться/отписаться от уведомлений
- **Логирование** — все отправленные уведомления сохраняются в базе данных

## Быстрый старт

1. Создайте бота через [@BotFather](https://t.me/BotFather) и получите токен
2. Скопируйте `.env.example` в `.env` и заполните:
   ```
   cp .env.example .env
   ```
3. Установите зависимости:
   ```
   pip install -r requirements.txt
   ```
4. Запустите:
   ```
   python main.py
   ```

## Docker

```bash
docker build -t donerhome-bot .
docker run -d --env-file .env -p 8080:8080 donerhome-bot
```

## Webhook API

Отправка уведомлений из вашего бэкенда:

```bash
# Уведомление конкретному пользователю
curl -X POST http://localhost:8080/api/notify \
  -H "Content-Type: application/json" \
  -H "X-Webhook-Signature: <hmac-sha256-signature>" \
  -d '{"event": "order_ready", "chat_id": 123456789, "message": "Ваш заказ готов!"}'

# Рассылка всем подписчикам
curl -X POST http://localhost:8080/api/notify \
  -H "Content-Type: application/json" \
  -H "X-Webhook-Signature: <hmac-sha256-signature>" \
  -d '{"event": "promo", "message": "Скидка 20% на все донеры!"}'
```

### Подпись запросов

Все запросы к API должны содержать заголовок `X-Webhook-Signature` с HMAC-SHA256 подписью тела запроса, используя `WEBHOOK_SECRET` как ключ.

## Команды бота

- `/start` — Запустить бота и подписаться на уведомления
- `/help` — Список команд
- `/subscribe` — Подписаться на уведомления
- `/unsubscribe` — Отписаться от уведомлений
