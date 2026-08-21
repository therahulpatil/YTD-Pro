import sys
import os

try:
    from colorama import init, Fore, Style
    init(autoreset=True)
except ImportError:
    class Fore:
        CYAN = GREEN = YELLOW = RED = MAGENTA = WHITE = RESET = ""
    class Style:
        BRIGHT = RESET_ALL = ""

from downloader import extract_info, download_video
from utils import get_default_downloads_dir

def draw_progress_bar(percent, width=30):
    filled = int(width * percent / 100)
    bar = '█' * filled + '░' * (width - filled)
    return bar

def cli_progress_callback(data):
    status = data.get('status')
    if status == 'downloading':
        percent = data.get('percent', 0.0)
        bar = draw_progress_bar(percent)
        downloaded = data.get('downloaded', '0 B')
        total = data.get('total', '0 B')
        speed = data.get('speed', 'N/A')
        eta = data.get('eta', 'N/A')
        
        sys.stdout.write(
            f"\r{Fore.YELLOW}[{bar}] {percent:5.1f}% | {downloaded} / {total} | {speed} | ETA: {eta}{Style.RESET_ALL}  "
        )
        sys.stdout.flush()
    elif status == 'merging':
        sys.stdout.write(f"\n{Fore.CYAN}⚙️  {data.get('message', 'Merging audio & video...')}{Style.RESET_ALL}\n")
        sys.stdout.flush()

def main():
    print(f"\n{Fore.CYAN}{Style.BRIGHT}==================================================")
    print(f"    🎬 YTD-Pro v2.0 — FULL HD & PLAYLIST DOWNLOADER ")
    print(f"=================================================={Style.RESET_ALL}\n")

    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        url = input(f"{Fore.WHITE}{Style.BRIGHT}Enter YouTube Video or Playlist URL: {Style.RESET_ALL}").strip()

    if not url:
        print(f"{Fore.RED}Error: No URL provided. Exiting.{Style.RESET_ALL}")
        return

    print(f"\n{Fore.YELLOW}🔍 Fetching URL details...{Style.RESET_ALL}")
    try:
        info = extract_info(url)
    except Exception as e:
        print(f"{Fore.RED}❌ Error fetching details: {e}{Style.RESET_ALL}")
        return

    quality_map = {'1': '1080p', '2': '720p', '3': '4k', '4': 'audio'}
    output_directory = get_default_downloads_dir()

    if info.get('is_playlist'):
        print(f"\n{Fore.GREEN}✔ Playlist Found:{Style.RESET_ALL}")
        print(f"  {Style.BRIGHT}Title:{Style.RESET_ALL} {info['title']}")
        print(f"  {Style.BRIGHT}Videos:{Style.RESET_ALL} {info['video_count']} items")

        print(f"\n{Fore.CYAN}Select Download Quality for Playlist:{Style.RESET_ALL}")
        print("  [1] 1080p Full HD (Recommended)")
        print("  [2] 720p HD")
        print("  [3] 4K (2160p Ultra HD)")
        print("  [4] Audio Only (MP3)")

        choice = input(f"{Style.BRIGHT}Choice [1-4] (Default 1): {Style.RESET_ALL}").strip()
        resolution = quality_map.get(choice, '1080p')

        confirm = input(f"\nDownload all {info['video_count']} videos in {resolution.upper()}? [Y/n]: ").strip().lower()
        if confirm == 'n':
            print("Operation canceled.")
            return

        print(f"\n{Fore.GREEN}🚀 Starting Batch Download of {info['video_count']} videos...{Style.RESET_ALL}\n")
        
        for idx, entry in enumerate(info['entries'], 1):
            print(f"\n{Fore.CYAN}[{idx}/{info['video_count']}] Downloading: {entry['title']}{Style.RESET_ALL}")
            res = download_video(entry['url'], output_dir=output_directory, resolution=resolution, progress_callback=cli_progress_callback)
            if res.get('error'):
                print(f"\n{Fore.RED}❌ Failed: {res['error']}{Style.RESET_ALL}")
            else:
                print(f"\n{Fore.GREEN}✔ Saved to: {res['file_path']}{Style.RESET_ALL}")

        print(f"\n{Fore.GREEN}{Style.BRIGHT}🎉 ALL PLAYLIST DOWNLOADS COMPLETED!{Style.RESET_ALL}\n")

    else:
        print(f"\n{Fore.GREEN}✔ Video Found:{Style.RESET_ALL}")
        print(f"  {Style.BRIGHT}Title:{Style.RESET_ALL} {info['title']}")
        print(f"  {Style.BRIGHT}Channel:{Style.RESET_ALL} {info['uploader']}")
        print(f"  {Style.BRIGHT}Duration:{Style.RESET_ALL} {info['duration']}")

        print(f"\n{Fore.CYAN}Select Download Quality:{Style.RESET_ALL}")
        print("  [1] 1080p Full HD (Recommended)")
        print("  [2] 720p HD")
        print("  [3] 4K (2160p Ultra HD)")
        print("  [4] Audio Only (MP3)")

        choice = input(f"{Style.BRIGHT}Choice [1-4] (Default 1): {Style.RESET_ALL}").strip()
        resolution = quality_map.get(choice, '1080p')

        print(f"\n{Fore.GREEN}🚀 Starting download in {resolution.upper()} quality...{Style.RESET_ALL}\n")
        res = download_video(url, output_dir=output_directory, resolution=resolution, progress_callback=cli_progress_callback)

        if res.get('error'):
            print(f"\n{Fore.RED}❌ Download Failed: {res['error']}{Style.RESET_ALL}")
        else:
            print(f"\n\n{Fore.GREEN}{Style.BRIGHT}🎉 SUCCESS! Video saved to: {res['file_path']}{Style.RESET_ALL}\n")

if __name__ == "__main__":
    main()
