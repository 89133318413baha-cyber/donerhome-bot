import hmac
import logging
from aiohttp import web
from aiogram import Bot
from pydantic import BaseModel
from app.config import settings
from app.database import log_notification, get_stats

logger = logging.getLogger(__name__)


class NotificationPayload(BaseModel):
    """Payload received from your backend via webhook."""
    event: str  # e.g. "order_created", "order_ready", "order_delivered"
    chat_id: int | None = None  # specific user, or None for broadcast
    message: str


def verify_signature(request: web.Request, body: bytes) -> bool:
    """Verify HMAC-SHA256 signature from X-Webhook-Signature header."""
    signature = request.headers.get("X-Webhook-Signature", "")
    expected = hmac.new(
        settings.webhook_secret.encode(), body, "sha256"
    ).hexdigest()
    return hmac.compare_digest(signature, expected)


def create_api_app(bot: Bot) -> web.Application:
    app = web.Application()

    async def handle_notify(request: web.Request) -> web.Response:
        body = await request.read()

        if not verify_signature(request, body):
            return web.json_response({"error": "invalid signature"}, status=403)

        try:
            payload = NotificationPayload.model_validate_json(body)
        except Exception as e:
            return web.json_response({"error": str(e)}, status=400)

        if payload.chat_id:
            try:
                await bot.send_message(
                    payload.chat_id, payload.message, parse_mode="HTML"
                )
                await log_notification(
                    payload.chat_id, payload.event, payload.message
                )
                return web.json_response({"ok": True, "sent_to": 1})
            except Exception as e:
                logger.error("Failed to send notification: %s", e)
                return web.json_response({"error": str(e)}, status=500)
        else:
            from app.scheduler import broadcast
            sent = await broadcast(bot, payload.message, event_type=payload.event)
            return web.json_response({"ok": True, "sent_to": sent})

    async def handle_health(request: web.Request) -> web.Response:
        return web.json_response({"status": "ok"})

    async def handle_status(request: web.Request) -> web.Response:
        stats = await get_stats()
        return web.json_response({
            "status": "ok",
            "stats": stats,
        })

    app.router.add_post("/api/notify", handle_notify)
    app.router.add_get("/api/health", handle_health)
    app.router.add_get("/api/status", handle_status)

    return app
