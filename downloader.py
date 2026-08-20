import os
import yt_dlp
from utils import get_ffmpeg_path, format_bytes, format_seconds

def extract_info(url: str) -> dict:
    """
    Extracts metadata for a YouTube video URL without downloading.
    Returns structured dictionary with title, duration, author, thumbnail, etc.
    """
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'skip_download': True,
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        
    # Standardize metadata
    duration = info.get('duration', 0)
    
    # Extract resolution options
    formats = info.get('formats', [])
    heights = set()
    for f in formats:
        h = f.get('height')
        vcodec = f.get('vcodec')
        if h and vcodec != 'none':
            heights.add(h)
            
    sorted_heights = sorted(list(heights), reverse=True)
    res_list = [f"{h}p" for h in sorted_heights]
    
    # Ensure 1080p is prominently listed if available or as default
    if "1080p" not in res_list and any(h >= 1080 for h in heights):
        res_list.append("1080p")
        
    return {
        'id': info.get('id'),
        'title': info.get('title', 'Unknown Title'),
        'uploader': info.get('uploader', info.get('channel', 'Unknown Channel')),
        'duration_seconds': duration,
        'duration': format_seconds(duration),
        'thumbnail': info.get('thumbnail'),
        'view_count': info.get('view_count', 0),
        'available_resolutions': res_list if res_list else ['1080p', '720p', '360p'],
        'description': info.get('description', '')[:200]
    }

def get_format_selector(resolution: str) -> str:
    """Returns appropriate yt-dlp format string based on requested resolution."""
    res_map = {
        '1080p': 'bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=1080]+bestaudio/best[height<=1080]/best',
        '720p': 'bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=720]+bestaudio/best[height<=720]/best',
        '480p': 'bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=480]+bestaudio/best[height<=480]/best',
        '360p': 'bestvideo[height<=360][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=360]+bestaudio/best[height<=360]/best',
        '4k': 'bestvideo[height<=2160]+bestaudio/best',
        'best': 'bestvideo+bestaudio/best',
        'audio': 'bestaudio/best'
    }
    return res_map.get(resolution.lower(), res_map['1080p'])

def download_video(url: str, output_dir: str = "downloads", resolution: str = "1080p", progress_callback=None) -> dict:
    """
    Downloads YouTube video at target resolution (defaulting to 1080p Full HD).
    Uses FFmpeg automatically to merge separate high-definition video and audio streams.
    """
    os.makedirs(output_dir, exist_ok=True)
    ffmpeg_path = get_ffmpeg_path()

    download_result = {'file_path': None, 'title': None, 'error': None}
    
    def internal_hook(d):
        if progress_callback:
            status = d.get('status')
            if status == 'downloading':
                downloaded = d.get('downloaded_bytes', 0)
                total = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
                speed = d.get('speed', 0)
                eta = d.get('eta', 0)
                percent = (downloaded / total * 100) if total > 0 else 0
                
                progress_callback({
                    'status': 'downloading',
                    'percent': round(percent, 1),
                    'downloaded_bytes': downloaded,
                    'total_bytes': total,
                    'downloaded': format_bytes(downloaded),
                    'total': format_bytes(total),
                    'speed': f"{format_bytes(speed)}/s" if speed else "N/A",
                    'eta': format_seconds(eta) if eta else "N/A"
                })
            elif status == 'finished':
                progress_callback({
                    'status': 'merging',
                    'percent': 99.0,
                    'message': 'Merging audio and video streams with FFmpeg...'
                })

    ydl_opts = {
        'format': get_format_selector(resolution),
        'outtmpl': os.path.join(output_dir, '%(title)s.%(ext)s'),
        'merge_output_format': 'mp4',
        'ffmpeg_location': ffmpeg_path,
        'quiet': False,
        'no_warnings': True,
        'progress_hooks': [internal_hook],
    }

    if resolution.lower() == 'audio':
        ydl_opts['postprocessors'] = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }]

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            if resolution.lower() == 'audio':
                filename = os.path.splitext(filename)[0] + '.mp3'
            elif not filename.endswith('.mp4'):
                filename = os.path.splitext(filename)[0] + '.mp4'
                
            download_result['file_path'] = filename
            download_result['title'] = info.get('title')
            
            if progress_callback:
                progress_callback({
                    'status': 'completed',
                    'percent': 100.0,
                    'file_path': filename,
                    'filename': os.path.basename(filename)
                })
                
    except Exception as e:
        download_result['error'] = str(e)
        if progress_callback:
            progress_callback({
                'status': 'error',
                'error': str(e)
            })

    return download_result
