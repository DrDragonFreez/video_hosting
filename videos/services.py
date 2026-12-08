import subprocess
import json
import os
from django.conf import settings


def process_video(video_instance):
    """
    Извлекает длительность и создает превью для видеофайла.
    """
    file_path = video_instance.video_file.path

    # 1. Получаем длительность видео
    try:
        # encoding='utf-8', errors='ignore' - ИСПРАВЛЕНИЕ ПРОБЛЕМЫ С КОДИРОВКОЙ WINDOWS
        result = subprocess.run(
            ['ffprobe', '-v', 'quiet', '-print_format', 'json', '-show_format', file_path],
            capture_output=True, text=True, encoding='utf-8', errors='ignore', check=True
        )
        metadata = json.loads(result.stdout)
        duration = int(float(metadata['format']['duration']))
        video_instance.duration = duration
    except Exception as e:
        print(f"Ошибка при получении длительности: {e}")
        video_instance.duration = 0

    # 2. Создаем превью (кадр на 2-й секунде видео)
    thumbnail_name = f"thumb_{video_instance.pk}.jpg"
    thumbnail_path = os.path.join(settings.MEDIA_ROOT, 'thumbnails', thumbnail_name)

    os.makedirs(os.path.dirname(thumbnail_path), exist_ok=True)

    try:
        subprocess.run(
            ['ffmpeg', '-ss', '00:00:02', '-i', file_path, '-vframes', '1',
             '-vf', 'scale=640:360', '-y', thumbnail_path],
            capture_output=True, check=True
        )
        video_instance.thumbnail = f'thumbnails/{thumbnail_name}'
    except Exception as e:
        print(f"Ошибка при создании превью: {e}")

    video_instance.save()