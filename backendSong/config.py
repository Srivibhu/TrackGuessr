# backendSong/config.py
import os

SPOTIFY_CLIENT_ID = os.environ.get("SPOTIFY_CLIENT_ID", "")
SPOTIFY_CLIENT_SECRET = os.environ.get("SPOTIFY_CLIENT_SECRET", "")
REDIRECT_URI = os.environ.get("REDIRECT_URI", "")
FLASK_SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "")
if not FLASK_SECRET_KEY:
    if os.environ.get("RENDER"):  # Render sets this on every service
        raise RuntimeError("Set FLASK_SECRET_KEY in Render. Without it anyone could forge a login.")
    FLASK_SECRET_KEY = "dev-secret"  # local development only
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://127.0.0.1:5000")  # or whatever local dev URL
_raw = os.getenv("ALLOWED_ORIGINS", "")
ALLOWED_ORIGINS = [o.strip() for o in _raw.split(",") if o.strip()]
