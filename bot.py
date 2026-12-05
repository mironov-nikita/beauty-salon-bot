import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand

from config import BOT_TOKEN
from data import MASTERS, SERVICES, due_reminders, mark_reminded
from handlers import router


async def reminders(bot):
    while True:
        for b in due_reminders():
            try:
                await bot.send_message(
                    b["user_id"],
                    f"Нагадуємо: сьогодні о {b['hour']}:00 {SERVICES[b['service']]['name'].lower()}, "
                    f"майстер {MASTERS[b['master']]['name']}. Якщо не встигаєте, скасуйте запис у /my",
                )
            except Exception as e:
                logging.warning("reminder %s: %s", b["id"], e)
            mark_reminded(b["id"])
        await asyncio.sleep(60)


async def main():
    logging.basicConfig(level=logging.INFO)
    bot = Bot(BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    await bot.set_my_commands([
        BotCommand(command="book", description="Записатися"),
        BotCommand(command="my", description="Мої записи"),
        BotCommand(command="cancel", description="Скасувати оформлення"),
    ])
    asyncio.create_task(reminders(bot))
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
