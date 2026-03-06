import asyncio
import logging
from aiohttp import web
from aiogram import Bot, Dispatcher
from app.config import settings
from app.database import init_db
from app.handlers import router
from app.scheduler import setup_scheduled_jobs
from app.webhook_api import create_api_app

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


async def main():
    # Init database
    await init_db()

    # Create bot and dispatcher
    bot = Bot(token=settings.bot_token)
    dp = Dispatcher()
    dp.include_router(router)

    # Setup scheduled notifications
    setup_scheduled_jobs(bot)

    # Create webhook API server
    api_app = create_api_app(bot)
    runner = web.AppRunner(api_app)
    await runner.setup()
    site = web.TCPSite(runner, settings.api_host, settings.api_port)
    await site.start()
    logger.info("Webhook API running on %s:%s", settings.api_host, settings.api_port)

    # Start polling for Telegram updates
    logger.info("Bot started polling...")
    try:
        await dp.start_polling(bot)
    finally:
        await runner.cleanup()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
