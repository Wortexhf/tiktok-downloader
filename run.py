import asyncio
import logging
import os
import sys
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import FSInputFile
from dotenv import load_dotenv
import tiktokdata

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

    try:
        loop = asyncio.get_event_loop()
        
        video_info = await loop.run_in_executor(
            None, 
            lambda: tiktokdata.download_video(url, DOWNLOAD_DIR)
        )
        
        filename = video_info['filename']
        title = video_info['title']
        uploader = video_info['uploader']

        if os.path.getsize(filename) > 50 * 1024 * 1024:
            await status_msg.edit_text("❌ Video is too large to send via Telegram API (limit 50MB).")
            os.remove(filename)
            return

        await status_msg.edit_text("📤 Sending video...")
        video_file = FSInputFile(filename)
        await message.answer_video(
            video_file,
            caption=f"🎥 {title}\n👤 {uploader}"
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
