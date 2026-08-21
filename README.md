# 🎬 YTD-Pro — YouTube Full HD (1080p) Video Downloader

A powerful Python application designed to download YouTube videos in **Full HD (1080p)** quality with high-definition audio. YouTube delivers 1080p and higher resolution streams separately; this application uses `yt-dlp` and automatically manages **FFmpeg** to merge video and audio streams seamlessly into standard MP4 files.

---

## 🌟 Features

- **Full HD 1080p Downloads**: Downloads full 1080p high-definition video along with clear audio.
- **Multiple Resolution Support**: Choose between 1080p, 720p, 4K (2160p), 480p, 360p, or Audio-only (MP3).
- **Automatic FFmpeg Integration**: Uses `imageio-ffmpeg` to automatically detect or supply FFmpeg binaries—no manual PATH configuration needed on Windows.
- **Dual Application Interfaces**:
  1. **CLI Mode (`main.py`)**: Interactive terminal application with progress bar and statistics.
  2. **Web Application Mode (`app.py`)**: Modern, browser-based user interface with video preview cards, resolution selectors, live progress bar, and direct download links.

---

## 🚀 Quick Setup & Installation

### Prerequisites
- **Python 3.8+** installed on your system.

### Install Dependencies

Open a terminal or command prompt in this directory and run:

```bash
pip install -r requirements.txt
```

This installs:
- `yt-dlp`: Core engine for fetching and downloading YouTube streams.
- `Flask`: Lightweight web server for the browser interface.
- `imageio-ffmpeg`: Automatic FFmpeg binary provider for stream merging.
- `colorama`: Colored terminal output for the CLI interface.

---

## 🐳 Production Docker Containerization

The application is containerized for production with **Gunicorn WSGI**, **non-root security users**, and built-in **container healthchecks**.

### Production Docker Features:
- **WSGI Server**: Powered by `Gunicorn` with worker thread pools for high-concurrency downloads.
- **Security Best Practices**: Runs as non-root `appuser` (UID 1000).
- **Stream Merging**: Pre-installed Linux `ffmpeg` binaries.
- **Health Monitoring**: Automated Docker healthchecks (`HEALTHCHECK`).
- **Volume Persistence**: Synchronizes `./downloads` directory between container and host machine via `DOWNLOAD_DIR=/app/downloads`.

### Option 1: Run using Docker Compose (Recommended)

Build and start the container in background mode:

```bash
docker compose up -d
```

- Access Web UI: **`http://127.0.0.1:5000`**
- View container health status: `docker compose ps`
- View container logs: `docker compose logs -f`
- Stop container: `docker compose down`

---

### Option 2: Build & Run with Docker CLI

1. **Build Docker image**:
   ```bash
   docker build -t ytd-pro:latest .
   ```

2. **Run Docker container**:
   ```bash
   docker run -d -p 5000:5000 -e DOWNLOAD_DIR=/app/downloads -v $(pwd)/downloads:/app/downloads --name ytd-pro ytd-pro:latest
   ```

---

## 💻 Usage Instructions (Without Docker)

### Option 1: Web Interface (Recommended)

To start the Web Application:

```bash
python app.py
```

1. Open your browser and navigate to: **`http://127.0.0.1:5000`**
2. Paste any YouTube video link into the input box and click **Fetch Video**.
3. Preview the video thumbnail, title, and channel.
4. Select **1080p Full HD (Recommended)** from the dropdown.
5. Click **Start Download** to monitor real-time progress and save the video directly to your computer!

---

### Option 2: Command Line Interface (CLI)

To use the interactive CLI tool:

```bash
python main.py
```

Or provide a YouTube URL directly:

```bash
python main.py "https://www.youtube.com/watch?v=YOUR_VIDEO_ID"
```

1. Enter the YouTube URL when prompted.
2. Select your desired resolution (`[1]` for 1080p Full HD).
3. The video will be downloaded into the `downloads/` folder in your project directory.

---

## 📁 Project Structure

```
YTD/
├── downloader.py      # Core YT-DLP wrapper & resolution stream logic
├── utils.py           # FFmpeg path locator and unit formatting utilities
├── main.py            # Command Line Interface (CLI) application
├── app.py             # Flask Web Server & API endpoints
├── templates/
│   └── index.html     # Modern Web UI template
├── downloads/         # Output directory for downloaded videos
├── requirements.txt   # Required Python packages
└── README.md          # Setup and usage guide
```

---

## 🔧 Troubleshooting

- **FFmpeg Warning**: If system FFmpeg is missing, the application automatically uses `imageio-ffmpeg`. Ensure `imageio-ffmpeg` is installed via `pip install imageio-ffmpeg`.
- **Bot Detection / Download Error**: `yt-dlp` updates regularly to bypass YouTube changes. If you encounter issue downloading a specific video, update `yt-dlp` via `pip install --upgrade yt-dlp`.

---

## 👤 Author & License

Developed with ❤️ by **[The.Rahul.Patil](https://github.com/therahulpatil)**.

- **GitHub Profile**: [github.com/therahulpatil](https://github.com/therahulpatil)
- **Copyright**: &copy; 2026 The.Rahul.Patil. All Rights Reserved.
- **Version**: `YTD-Pro v2.0`


