import asyncio
import logging
import os
import sys
from functools import partial

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.methods import DeleteWebhook
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from dotenv import load_dotenv

from src.scheduler import run_status_scheduler, start_check

load_dotenv()


def setup_logging(level: int = logging.INFO) -> None:
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stdout,
    )
    logging.getLogger("apscheduler").setLevel(logging.WARNING)
    logging.getLogger("aiogram").setLevel(logging.WARNING)


async def main() -> None:
    VMS_URL = os.getenv("VMS_URL")
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    CHAT_ID = int(os.getenv("CHAT_ID"))
    TZ = "Europe/Moscow"
    setup_logging()

    logger = logging.getLogger(__name__)

    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    await bot(DeleteWebhook(drop_pending_updates=True))

    sched = AsyncIOScheduler(timezone=TZ)

    try:
        logger.info("app starting...")

        sched.start()

        sched.add_job(
            partial(run_status_scheduler, sched, VMS_URL, bot, CHAT_ID, TZ),
            trigger=IntervalTrigger(minutes=10),
            id="vms_status_job",
            max_instances=1,
            misfire_grace_time=60,
            coalesce=True,
            replace_existing=True,
        )

        await start_check(url=VMS_URL, bot=bot, chat_id=CHAT_ID)

        logger.info("app started")

        await dp.start_polling(bot)

    finally:
        logger.info("app stopping...")
        if sched.running:
            sched.shutdown(wait=False)
        await bot.session.close()
        logger.info("app stopped")


if __name__ == "__main__":
    asyncio.run(main())
