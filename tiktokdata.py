import yt_dlp
import os

def download_video(url: str, download_dir: str) -> dict:
    """
    Завантажує відео з TikTok за допомогою yt-dlp.
    Повертає словник з шляхом до файлу та метаданими.
    """
    ydl_opts = {
        'format': 'best',
        'outtmpl': f'{download_dir}/%(id)s.%(ext)s',
        'quiet': True,
        'noplaylist': True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)

    return {
        'filename': filename,
        'title': info.get('title', 'TikTok Video'),
        'uploader': info.get('uploader', 'Unknown')
    }
