import os
import re
import tempfile
import shutil
from pathlib import Path
from urllib.parse import urlparse

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.background import BackgroundTask
from pydantic import BaseModel, HttpUrl
import yt_dlp

app = FastAPI(title="Personal Media Downloader")

ALLOWED_HOSTS = {
    "youtube.com", "www.youtube.com", "m.youtube.com",
    "youtu.be", "music.youtube.com", "youtube-nocookie.com",
}

class DownloadRequest(BaseModel):
    url: HttpUrl
    format: str = "mp3"

def valid_youtube_url(raw: str) -> bool:
    host = (urlparse(raw).hostname or "").lower()
    return host in ALLOWED_HOSTS or host.endswith(".youtube.com")

@app.get("/api/health")
def health():
    return {"ok": True}

@app.post("/api/download")
def download(req: DownloadRequest):
    url = str(req.url)
    if not valid_youtube_url(url):
        raise HTTPException(400, "Please enter a valid YouTube URL.")
    if req.format not in {"mp3", "mp4"}:
        raise HTTPException(400, "Choose MP3 or MP4.")

    workdir = Path(tempfile.mkdtemp(prefix="personal-download-"))
    output_template = str(workdir / "media.%(ext)s")
    opts = {
        "outtmpl": output_template,
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "restrictfilenames": True,
        "max_filesize": 500 * 1024 * 1024,
        "socket_timeout": 30,
        "retries": 2,
    }
    if req.format == "mp3":
        opts.update({
            "format": "bestaudio/best",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
        })
    else:
        opts.update({
            "format": "bv*[height<=1080]+ba/b[height<=1080]",
            "merge_output_format": "mp4",
        })

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get("title") or "youtube-download"
        candidates = [p for p in workdir.iterdir() if p.is_file()]
        if not candidates:
            raise RuntimeError("The downloader did not create an output file.")
        result = candidates[0]
        safe_title = re.sub(r"[^A-Za-z0-9._-]+", "_", title).strip("._")[:90] or "download"
        suffix = ".mp3" if req.format == "mp3" else ".mp4"
        download_name = safe_title + suffix

        def cleanup():
            shutil.rmtree(workdir, ignore_errors=True)

        return FileResponse(
            result,
            media_type="audio/mpeg" if req.format == "mp3" else "video/mp4",
            filename=download_name,
            background=BackgroundTask(shutil.rmtree, workdir, ignore_errors=True),
        )
    except Exception as exc:
        shutil.rmtree(workdir, ignore_errors=True)
        message = str(exc)
        if "Private video" in message or "members-only" in message.lower():
            raise HTTPException(422, "This video is private or access-restricted.")
        raise HTTPException(502, "Download failed. The video may be unavailable, restricted, or unsupported.")

app.mount("/", StaticFiles(directory="static", html=True), name="static")
