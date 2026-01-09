import base64
import hashlib
import json
import os
from datetime import datetime, timedelta

from valutatrade_hub.infra.database import BASE_DIR

TOKEN_FILE = BASE_DIR / ".valutatrade_token"
TOKEN_SECRET = "valutatrade_secret_key_2025"
TOKEN_TTL_HOURS = 24


def generate_token(username: str) -> str:
    timestamp = datetime.now().isoformat()
    data = {
        "username": username,
        "timestamp": timestamp,
    }
    json_data = json.dumps(data)
    encoded = base64.b64encode(json_data.encode()).decode()
    signature = hashlib.sha256((encoded + TOKEN_SECRET).encode()).hexdigest()
    token = f"{encoded}.{signature}"
    return token


def verify_token(token: str) -> dict:
    if not token:
        return None

    try:
        parts = token.split(".")
        if len(parts) != 2:
            return None

        encoded, signature = parts
        expected_signature = hashlib.sha256((encoded + TOKEN_SECRET).encode()).hexdigest()

        if signature != expected_signature:
            return None

        decoded = base64.b64decode(encoded).decode()
        data = json.loads(decoded)

        timestamp_str = data.get("timestamp")
        if not timestamp_str:
            return None

        token_time = datetime.fromisoformat(timestamp_str)
        now = datetime.now()
        if now - token_time > timedelta(hours=TOKEN_TTL_HOURS):
            return None

        return data
    except Exception:
        return None


def save_token_to_env(token: str):
    try:
        with open(TOKEN_FILE, "w", encoding="utf-8") as f:
            f.write(token)
        os.chmod(TOKEN_FILE, 0o600)
    except Exception:
        pass


def get_token_from_env() -> str:
    try:
        if TOKEN_FILE.exists():
            with open(TOKEN_FILE, "r", encoding="utf-8") as f:
                return f.read().strip()
    except Exception:
        pass
    return ""


def clear_token():
    try:
        if TOKEN_FILE.exists():
            TOKEN_FILE.unlink()
    except Exception:
        pass


def get_authenticated_username() -> str:
    token = get_token_from_env()
    if not token:
        return None

    data = verify_token(token)
    if not data:
        return None

    print(data)
    return data.get("username")

