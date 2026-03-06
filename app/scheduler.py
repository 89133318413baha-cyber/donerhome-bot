import logging
from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.database import get_subscribed_users, log_notification

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


async def broadcast(bot: Bot, text: str, event_type: str = "broadcast") -> int:
    """Send a message to all subscribed users. Returns count of successful sends."""
    users = await get_subscribed_users()
    sent = 0
    for chat_id in users:
        try:
            await bot.send_message(chat_id, text, parse_mode="HTML")
            await log_notification(chat_id, event_type, text)
            sent += 1
        except Exception as e:
            logger.warning("Failed to send to %s: %s", chat_id, e)
    logger.info("Broadcast '%s' sent to %d/%d users", event_type, sent, len(users))
    return sent


def setup_scheduled_jobs(bot: Bot) -> None:
    """Register cron-based notification jobs."""

    # Daily lunch promo — every day at 11:00
    @scheduler.scheduled_job("cron", hour=11, minute=0, id="lunch_promo")
    async def lunch_promo():
        await broadcast(
            bot,
            "🍖 <b>Время обеда!</b>\n"
            "Закажи донер со скидкой 15% с 11:00 до 14:00.\n"
            "Используй промокод: <code>OBED15</code>",
            event_type="lunch_promo",
        )

    # Weekend special — Saturday at 10:00
    @scheduler.scheduled_job("cron", day_of_week="sat", hour=10, minute=0, id="weekend_special")
    async def weekend_special():
        await broadcast(
            bot,
            "🎉 <b>Выходной спешл!</b>\n"
            "Двойная порция мяса в каждом донере — только по субботам!",
            event_type="weekend_special",
        )

    scheduler.start()
    logger.info("Scheduler started with %d jobs", len(scheduler.get_jobs()))
