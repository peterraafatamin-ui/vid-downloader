# YT Pocket Downloader

A mobile-first web app/PWA with MP3 and MP4 choices. It is designed for personal downloads of content you own or are authorized to download.

## Important hosting note
This project is **not hosted yet**. A free cloud host must be connected/deployed before the iPhone URL can work. Free hosts can sleep, throttle bandwidth, restrict disk use, or stop long-running downloads. Do not upload private credentials or use this for restricted videos.

## Deploy as a Hugging Face Docker Space
1. Sign in to Hugging Face and create a new **Space**.
2. Choose **Docker** as the Space SDK and a free CPU hardware option.
3. Upload the contents of this project to the Space repository (keep `Dockerfile` at the repository root).
4. Wait for the Space to build. Open the Space URL; it should show YT Pocket.
5. On iPhone, open that URL in Safari → Share → Add to Home Screen.

If the free Space cannot complete a particular download, try a shorter/smaller video or use a host with sufficient resources. This app does not bypass DRM, private access, or YouTube restrictions. YouTube's terms and applicable law still apply.

## Run locally for testing
Requires Python 3.11+ and FFmpeg:
```bash
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 7860
```
Open `http://127.0.0.1:7860`.
