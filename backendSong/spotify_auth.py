# backendSong/spotify_auth.py

import base64
import hmac
import requests
import secrets
import time
from urllib.parse import urlencode
from flask import session, redirect, request

from config import SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, REDIRECT_URI, FRONTEND_URL

TOKEN_URL = "https://accounts.spotify.com/api/token"


def _encode_client_credentials():
    creds = f"{SPOTIFY_CLIENT_ID}:{SPOTIFY_CLIENT_SECRET}"
    return base64.b64encode(creds.encode()).decode()


# -------------------------------------------
# 1. Redirect user to Spotify login
# -------------------------------------------
def spotify_login():
    scope = "user-top-read playlist-read-private playlist-read-collaborative"

    # A one-time value that must come back unchanged, so nobody can finish a login the user didn't start
    session["oauth_state"] = secrets.token_urlsafe(32)
    auth_url = "https://accounts.spotify.com/authorize?" + urlencode({
        "client_id": SPOTIFY_CLIENT_ID,
        "response_type": "code",
        "redirect_uri": REDIRECT_URI,
        "scope": scope,
        "state": session["oauth_state"],
        "show_dialog": "true",  # forces Spotify to show the chooser every time
    })

    return redirect(auth_url)


# -------------------------------------------
# 2. Spotify redirects back -> exchange code
# -------------------------------------------
def spotify_callback():
    expected = session.pop("oauth_state", None)
    returned = request.args.get("state", "")
    if not expected or not hmac.compare_digest(expected.encode(), returned.encode()):
        return "Login expired or was not started here. Please try again.", 400

    code = request.args.get("code")

    if not code:
        return "Authorization failed.", 400

    token_data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": REDIRECT_URI,
    }

    headers = {
        "Authorization": f"Basic {_encode_client_credentials()}",
        "Content-Type": "application/x-www-form-urlencoded",
    }

    response = requests.post(TOKEN_URL, data=token_data, headers=headers, timeout=10)
    tokens = response.json()

    if "access_token" not in tokens:
        return f"Error fetching token: {tokens}", 400

    # Save tokens in session
    session["access_token"] = tokens["access_token"]
    session["refresh_token"] = tokens.get("refresh_token")
    session["expires_at"] = time.time() + tokens["expires_in"]

    return redirect(FRONTEND_URL)


# -------------------------------------------
# 3. Auto-refresh access token if expired
# -------------------------------------------
def get_valid_token():
    """
    Returns a valid access token from the session, refreshing if needed.
    """
    if "access_token" not in session:
        return None

    expires_at = session.get("expires_at", 0)

    # If not close to expiring, just use current token
    if time.time() < expires_at - 60:
        return session["access_token"]

    # Need to refresh token
    refresh_token = session.get("refresh_token")
    if not refresh_token:
        return None

    refresh_data = {
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
    }

    headers = {
        "Authorization": f"Basic {_encode_client_credentials()}",
        "Content-Type": "application/x-www-form-urlencoded",
    }

    response = requests.post(TOKEN_URL, data=refresh_data, headers=headers, timeout=10)
    tokens = response.json()

    if "access_token" not in tokens:
        print("Failed to refresh token:", tokens)
        return None

    new_access = tokens["access_token"]
    expires_in = tokens.get("expires_in", 3600)

    session["access_token"] = new_access
    session["expires_at"] = time.time() + expires_in

    return new_access
