
import os
import time
from pathlib import Path

import jwt
import requests
from dotenv import load_dotenv

# Load .env from the project root
PROJECT_FOLDER = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_FOLDER / ".env", override=True)


def create_app_jwt():
    app_id = os.getenv("GITHUB_APP_ID")
    private_key_path = os.getenv("GITHUB_PRIVATE_KEY_PATH")

    if not app_id:
        raise ValueError("GITHUB_APP_ID is missing from .env")

    if not private_key_path:
        raise ValueError("GITHUB_PRIVATE_KEY_PATH is missing from .env")

    key_path = Path(private_key_path)

    if not key_path.is_file():
        raise FileNotFoundError("GitHub private key file was not found")

    private_key = key_path.read_text(encoding="utf-8")

    now = int(time.time())

    payload = {
        "iat": now - 60,
        "exp": now + 540,
        "iss": app_id
    }

    return jwt.encode(payload, private_key, algorithm="RS256")


def get_installation_access_token():
    installation_id = os.getenv("GITHUB_INSTALLATION_ID")

    if not installation_id:
        raise ValueError("GITHUB_INSTALLATION_ID is missing from .env")

    app_jwt = create_app_jwt()

    url = (
        "https://api.github.com/app/installations/"
        f"{installation_id}/access_tokens"
    )

    headers = {
        "Authorization": f"Bearer {app_jwt}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    response = requests.post(url, headers=headers, timeout=30)

    if response.status_code != 201:
        raise RuntimeError(
            f"GitHub installation token request failed: "
            f"HTTP {response.status_code}"
        )

    token = response.json().get("token")

    if not token:
        raise RuntimeError("GitHub did not return an installation token")

    return token
