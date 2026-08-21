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

## 🐳 Docker Containerization

The application is fully containerized with **Docker** and **Docker Compose**.

### Option 1: Run using Docker Compose (Recommended)

To build and launch the application container:

```bash
docker compose up -d
```

Access the Web UI at **`http://127.0.0.1:5000`**.  
All downloaded videos will automatically save to the `./downloads` folder on your host machine via volume mapping!

To stop the container:
```bash
docker compose down
```

---

### Option 2: Build & Run with Docker CLI

1. **Build Docker image**:
   ```bash
   docker build -t youtube-downloader-hd .
   ```

2. **Run Docker container**:
   ```bash
   docker run -d -p 5000:5000 -v $(pwd)/downloads:/app/downloads --name ytd-app youtube-downloader-hd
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

Developed with ❤️ by **[Rahul Patil](https://github.com/therahulpatil)**.

- **GitHub Profile**: [github.com/therahulpatil](https://github.com/therahulpatil)
- **Repository**: [YTD-Pro](https://github.com/therahulpatil/YTD-Pro)
- **Copyright**: &copy; 2026 Rahul Patil. All Rights Reserved.
- **Version**: `YTD-Pro v2.0`

