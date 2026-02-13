from datetime import datetime, time
from zoneinfo import ZoneInfo

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from src.fetch_status import fetch_vms_status


async def run_status_scheduler(
    sched: AsyncIOScheduler, url: str, bot: Bot, chat_id: int, tz: str
) -> None:

    target_status = "Документы переданы в Консульство"
    now = datetime.now(ZoneInfo(tz)).time()

    result = await fetch_vms_status(url)

    if result is None:
        return

    match result:
        case (head_text, status_text) if time(20, 30) <= now < time(20, 40):
            return await bot.send_message(
                chat_id=chat_id, text=f"<b>{head_text}</b>\n{status_text}"
            )

        case (_, status_text) if status_text == target_status:
            return

        case (head_text, status_text):
            await bot.send_message(
                chat_id=chat_id, text=f"<b>{head_text}</b>\n{status_text}"
            )
            sched.remove_all_jobs()
            return


async def start_check(url: str, bot: Bot, chat_id: int) -> None:
    result = await fetch_vms_status(url)
    if result is None:
        await bot.send_message(
            chat_id=chat_id, text="Не удалось получить данные из сайта VMS"
        )
    else:
        head_text, status_text = result
        await bot.send_message(
            chat_id=chat_id, text=f"<b>{head_text}</b>\n{status_text}"
        )
