import os
import shutil
import re

def get_ffmpeg_path() -> str:
    """
    Locates FFmpeg executable on the system.
    Checks system PATH first; if not found, falls back to imageio_ffmpeg bundled binary.
    """
    system_ffmpeg = shutil.which("ffmpeg")
    if system_ffmpeg:
        return system_ffmpeg
    
    try:
        import imageio_ffmpeg
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        if os.path.exists(ffmpeg_exe):
            return ffmpeg_exe
    except Exception as e:
        print(f"[Warning] Failed to resolve imageio-ffmpeg: {e}")

    return "ffmpeg"  # fallback default

def format_bytes(size: float) -> str:
    """Formats bytes to human-readable string (e.g., 12.5 MB)."""
    if size is None or size < 0:
        return "Unknown"
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} PB"

def format_seconds(seconds: float) -> str:
    """Formats seconds into HH:MM:SS or MM:SS."""
    if not seconds:
        return "00:00"
    seconds = int(seconds)
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"

def sanitize_filename(filename: str) -> str:
    """Sanitizes string for safe filesystem usage."""
    return re.sub(r'[\\/*?:"<>|]', "", filename).strip()

def get_default_downloads_dir() -> str:
    r"""
    Returns OS user default Downloads directory.
    Checks DOWNLOAD_DIR environment variable (for Docker / custom configs) first.
    Falls back to C:\Users\<User>\Downloads\YTD-Pro or ~/Downloads/YTD-Pro
    """
    env_dir = os.environ.get("DOWNLOAD_DIR")
    if env_dir:
        os.makedirs(env_dir, exist_ok=True)
        return env_dir

    home = os.path.expanduser('~')
    user_downloads = os.path.join(home, 'Downloads', 'YTD-Pro')
    try:
        os.makedirs(user_downloads, exist_ok=True)
        return user_downloads
    except Exception:
        # Fallback to local downloads folder if permission restricted
        local_dir = os.path.join(os.getcwd(), 'downloads')
        os.makedirs(local_dir, exist_ok=True)
        return local_dir

