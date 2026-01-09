import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from dotenv import load_dotenv
import yt_dlp
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, FSInputFile
from moviepy import VideoFileClip


load_dotenv()


BOT_TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

if not os.path.exists("temp"):
    os.makedirs("temp")


@dp.message(F.video | F.document)
async def handle_video(message:Message):
    video = message.video or message.document
    if message.document and not message.document.mime_type.startswith("video/"):
        return
    status_msg = await message.answer("Downloading video...")
    video_path = f"temp/{video.file_id}.mp4"
    audio_path = f"temp/{video.file_id}.mp3"

    try:
        file = await bot.get_file(video.file_id)
        await bot.download_file(file.file_path, video_path)
        await status_msg.edit_text("Converting to MP3...")

        with VideoFileClip(video_path) as clip:
            clip.audio.write_audiofile(audio_path, logger=None)
        
        await status_msg.edit_text("Sending audio back ...")
        audio_file = FSInputFile(audio_path)
        await message.answer_audio(audio_file, caption="Here is your audio!")
        await status_msg.delete()
    except Exception as e:
        logging.error(f"Error {e}")
        await message.answer("Sorry, I couldn't process that video.")
    finally:
        if os.path.exists(video_path):
            os.remove(video_path)
        if os.path.exists(audio_path):
            os.remove(audio_path)

async def main():
    print("Bot is listening for videos ...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())