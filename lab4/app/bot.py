import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from dotenv import load_dotenv

from whisper_client import transcribe
from qwen_client import summarize

load_dotenv()
logging.basicConfig(level=logging.INFO)

dp = Dispatcher()
lock = asyncio.Lock()


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Надішліть голосове повідомлення для сумаризації."
    )


@dp.message(F.voice | F.video_note)
async def on_audio(message: Message, bot: Bot):
    media = message.voice or message.video_note

    if media.duration > 120:
        await message.reply("Максимальна тривалість — 120 с.")
        return

    status = await message.reply("Очікування обробки...")

    try:
        async with lock:
            await status.edit_text("Транскрибація...")
            audio = await bot.download(media.file_id)
            text = await transcribe(audio.read())
            print("------------"+text)

            if not text or text in {"[BLANK_AUDIO]", "(тиша)"}:
                await status.edit_text("Не вдалося розпізнати мовлення.")
                return

            await status.edit_text("Сумаризація...")
            summary = await summarize(text)

            await status.edit_text(
                f"Короткий зміст:\n\n{summary}"[:4096]
            )

    except Exception:
        logging.exception("Помилка обробки повідомлення")
        await status.edit_text("Помилка обробки повідомлення.")


async def main():
    bot = Bot(token=os.environ["BOT_TOKEN"])
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())