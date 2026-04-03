import os
import time
from app.config import settings


def cleanup_temp_files(temp_dir: str = "/app/temp") -> int:
    """清理超过 TTL 的临时文件"""
    if not os.path.exists(temp_dir):
        return 0

    now = time.time()
    removed = 0
    for filename in os.listdir(temp_dir):
        filepath = os.path.join(temp_dir, filename)
        if os.path.isfile(filepath):
            file_age = now - os.path.getmtime(filepath)
            if file_age > settings.TEMP_FILE_TTL:
                os.remove(filepath)
                removed += 1
    return removed
