import asyncio
import logging
import os
import sys
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import FSInputFile
from dotenv import load_dotenv
import yt_dlp

load_dotenv()

logging.basicConfig(level=logging.INFO, stream=sys.stdout)

TOKEN = os.getenv("BOT_TOKEN")

DOWNLOAD_DIR = "downloads"
if not os.path.exists(DOWNLOAD_DIR):
    os.makedirs(DOWNLOAD_DIR)

bot = Bot(token=TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer(
        "Hello! 👋\n"
        "I am a bot for downloading TikTok videos.\n"
        "Just send me a link to the video, and I will try to download it."
    )

@dp.message(F.text.contains("tiktok.com"))
async def download_tiktok_video(message: types.Message):
    url = message.text.strip()
    status_msg = await message.reply("⏳ Starting download...")

    ydl_opts = {
        'format': 'best',
        'outtmpl': f'{DOWNLOAD_DIR}/%(id)s.%(ext)s',
        'quiet': True,
        'noplaylist': True,
        # 'max_filesize': 50 * 1024 * 1024
    }

    try:
        loop = asyncio.get_event_loop()
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = await loop.run_in_executor(None, lambda: ydl.extract_info(url, download=True))
            filename = ydl.prepare_filename(info)

        if os.path.getsize(filename) > 50 * 1024 * 1024:
            await status_msg.edit_text("❌ Відео занадто велике для відправки через Telegram API (ліміт 50MB).")
            os.remove(filename)
            return

        await status_msg.edit_text("📤 Відправляю відео...")
        video_file = FSInputFile(filename)
        await message.answer_video(
            video_file,
            caption=f"🎥 {info.get('title', 'TikTok Video')}\n👤 {info.get('uploader', 'Unknown')}"
        )

        os.remove(filename)
        await status_msg.delete()

    except Exception as e:
        logging.error(f"Error downloading: {e}")
        await status_msg.edit_text("❌ Failed to download video. Check the link or try again later.")
        try:
            if 'filename' in locals() and os.path.exists(filename):
                os.remove(filename)
        except:
            pass

async def main():
    if not TOKEN or TOKEN == "YOUR_BOT_TOKEN_HERE":
        logging.error("Bot token not found! Open the .env file and paste your token.")
        return
        
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("Bot stopped")
