import re
import os
import yt_dlp

DOWNLOAD_DIR = 'downloades'
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


def extract_youtube_id(url: str) -> str:
    """Extract 11-character video ID from YouTube URL."""
    regex = r"(?:youtube\.com\/(?:[^\/]+\/.+\/|(?:v|e(?:mbed)?|shorts|live)\/|.*[?&]v=)|youtu\.be\/)([a-zA-Z0-9_-]{11})"
    match = re.search(regex, url)
    return match.group(1) if match else ""


def get_youtube_info(url: str) -> dict:
    """Fetch video metadata fast without downloading full audio."""
    video_id = extract_youtube_id(url)
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            duration_secs = info.get("duration") or 0
            mins = int(duration_secs) // 60
            secs = int(duration_secs) % 60
            duration_str = f"{mins}:{secs:02d}" if duration_secs else "N/A"

            return {
                "video_id": info.get("id") or video_id,
                "title": info.get("title", "YouTube Video"),
                "channel": info.get("uploader") or info.get("channel") or "Unknown Channel",
                "duration": duration_str,
                "duration_seconds": duration_secs,
                "view_count": info.get("view_count", 0),
                "thumbnail": info.get("thumbnail") or f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg",
                "upload_date": info.get("upload_date", ""),
                "description": (info.get("description") or "")[:300],
            }
    except Exception as e:
        print(f"Metadata extraction error: {e}")
        return {
            "video_id": video_id,
            "title": "YouTube Video",
            "channel": "YouTube",
            "duration": "N/A",
            "duration_seconds": 0,
            "view_count": 0,
            "thumbnail": f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg" if video_id else "",
            "upload_date": "",
            "description": "",
        }


def download_youtube_audio(url :str) ->str:
    output_path = os.path.join(DOWNLOAD_DIR, "%(title)s.%(ext)s")
    
    # Primary attempt: Extract WAV using FFmpeg postprocessor
    try:
        ydl_opts = {
            "format": "bestaudio/best",
            "outtmpl": output_path,
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "wav",
                    "preferredquality": "192",
                }
            ],
            "quiet": True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            for ext in [".webm", ".m4a", ".mp3", ".ogg", ".opus"]:
                filename = filename.replace(ext, ".wav")
            if os.path.exists(filename):
                return filename
    except Exception as e:
        msg = str(e)
        print(f"FFmpeg extract audio notice: {msg}.")
        # If YouTube requires sign-in / cookies, attempt to retry using browser cookies
        if "Sign in to confirm" in msg or "cookies" in msg or "authentication" in msg.lower():
            print("Detected YouTube sign-in / cookie requirement. Retrying using browser cookies (chrome → firefox)...")
            # Try chrome then firefox cookie extraction (yt-dlp supports cookiesfrombrowser)
            for browser in ("chrome", "firefox"):
                try:
                    retry_opts = ydl_opts.copy()
                    retry_opts.update({"cookiesfrombrowser": browser, "quiet": True})
                    with yt_dlp.YoutubeDL(retry_opts) as ydl:
                        info = ydl.extract_info(url, download=True)
                        filename = ydl.prepare_filename(info)
                        for ext in [".webm", ".m4a", ".mp3", ".ogg", ".opus"]:
                            filename = filename.replace(ext, ".wav")
                        if os.path.exists(filename):
                            return filename
                except Exception as e2:
                    print(f"cookiesfrombrowser={browser} attempt failed: {e2}")
            print("Browser-cookies retry failed. Trying local cookies file if available...")
            # Try a local cookies file path from env or common filenames
            cookie_env = os.getenv("YT_COOKIES")
            candidates = [cookie_env] if cookie_env else []
            candidates += ["youtube_cookies.txt", "cookies.txt", "yt_cookies.txt"]
            for c in candidates:
                if not c:
                    continue
                if os.path.exists(c):
                    try:
                        retry_opts = ydl_opts.copy()
                        retry_opts.update({"cookiefile": c, "quiet": True})
                        print(f"Attempting download with cookiefile={c} ...")
                        with yt_dlp.YoutubeDL(retry_opts) as ydl:
                            info = ydl.extract_info(url, download=True)
                            filename = ydl.prepare_filename(info)
                            for ext in [".webm", ".m4a", ".mp3", ".ogg", ".opus"]:
                                filename = filename.replace(ext, ".wav")
                            if os.path.exists(filename):
                                return filename
                    except Exception as e3:
                        print(f"cookiefile={c} attempt failed: {e3}")
            print("All cookie-based retries failed. You may need to export cookies manually and set yt-dlp to use them (see https://github.com/yt-dlp/yt-dlp/wiki/FAQ#how-do-i-pass-cookies-to-yt-dlp).")
        else:
            print("Falling back to direct audio download stream...")

    # Secondary attempt: Download raw best audio without FFmpeg postprocessing
    ydl_opts_raw = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(DOWNLOAD_DIR, "audio_%(id)s.%(ext)s"),
        "quiet": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts_raw) as ydl:
        info = ydl.extract_info(url, download=True)
        raw_filename = ydl.prepare_filename(info)

    if raw_filename.endswith(".wav"):
        return raw_filename

    try:
        return convert_to_wav(raw_filename)
    except Exception as conv_err:
        print(f"Pydub conversion notice: {conv_err}. Using downloaded audio file directly.")
        return raw_filename




def convert_to_wav(input_path: str) -> str:
    """Convert any audio/video file to WAV format using pydub."""
    output_path = os.path.splitext(input_path)[0] + "_converted.wav"
    # Use ffmpeg CLI for reliable conversion on systems without pydub C-extensions
    import shutil
    import subprocess

    ffmpeg_cmd = shutil.which("ffmpeg")
    if not ffmpeg_cmd:
        raise RuntimeError("ffmpeg not found on PATH. Install ffmpeg or add it to PATH.")

    cmd = [
        ffmpeg_cmd,
        "-y",
        "-i",
        input_path,
        "-ac",
        "1",
        "-ar",
        "16000",
        output_path,
    ]
    subprocess.run(cmd, check=True)
    return output_path



def chunk_audio(wav_path : str , chunk_minutes : int = 10) -> list:
    # Use ffmpeg segmenting to split into chunks (avoids pydub / pyaudioop dependency)
    import shutil
    import subprocess

    ffmpeg_cmd = shutil.which("ffmpeg")
    if not ffmpeg_cmd:
        raise RuntimeError("ffmpeg not found on PATH. Install ffmpeg or add it to PATH.")

    seconds = chunk_minutes * 60
    out_pattern = os.path.splitext(wav_path)[0] + "_chunk_%03d.wav"
    cmd = [
        ffmpeg_cmd,
        "-y",
        "-i",
        wav_path,
        "-ac",
        "1",
        "-ar",
        "16000",
        "-f",
        "segment",
        "-segment_time",
        str(seconds),
        "-reset_timestamps",
        "1",
        out_pattern,
    ]
    subprocess.run(cmd, check=True)

    # Collect generated chunks
    chunks = []
    i = 0
    while True:
        candidate = out_pattern % i
        if os.path.exists(candidate):
            chunks.append(candidate)
            i += 1
        else:
            break

    # If ffmpeg produced no chunks (very short audio), return the original wav_path
    if not chunks:
        return [wav_path]

    return chunks

def process_input(source: str) -> list:
    if source.startswith("http://") or source.startswith("https://"):
        print("Detected YouTube URL. Downloading audio...")
        wav_path = download_youtube_audio(source)
    else:
        print("Detected local file. Converting to WAV...")
        wav_path = convert_to_wav(source)

    print("Chunking audio...")
    chunks = chunk_audio(wav_path)
    print(f"Audio ready — {len(chunks)} chunk(s) created.")
    return chunks