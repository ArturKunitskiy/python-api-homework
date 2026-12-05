import json
import os
import socket
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://api.github.com"


def build_url(path: str, params: dict | None = None) -> str:
    url = API + path
    if params:
        url += "?" + urlencode(params)
    return url


def get_token() -> str | None:
    token = os.getenv("GITHUB_TOKEN")
    return token.strip() if token and token.strip() else None


def require_token() -> str:
    token = get_token()
    if not token:
        raise RuntimeError(
            "GITHUB_TOKEN is not set. Configure it in PyCharm "
            "(Run Configuration -> Environment variables) or PowerShell: "
            '$env:GITHUB_TOKEN="your_token"'
        )
    return token


def github(method: str, path: str, data=None, params: dict | None = None, timeout: int = 15):
    url = build_url(path, params)
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "python-homework-client",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = get_token()
    if token:
        headers["Authorization"] = f"Bearer {token}"

    body = None
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = Request(url, data=body, headers=headers, method=method)
    try:
        with urlopen(request, timeout=timeout) as response:
            raw = response.read()
            if not raw:
                return response.status, dict(response.headers), None
            try:
                payload = json.loads(raw)
            except json.JSONDecodeError as error:
                raise RuntimeError(f"Invalid JSON in response: {error}") from error
            return response.status, dict(response.headers), payload
    except HTTPError as error:
        raw = error.read()
        try:
            payload = json.loads(raw) if raw else None
        except json.JSONDecodeError:
            payload = {"message": raw.decode("utf-8", errors="replace")}
        return error.code, dict(error.headers), payload
    except (TimeoutError, socket.timeout) as error:
        raise RuntimeError(f"Request timed out after {timeout}s") from error
    except URLError as error:
        if isinstance(error.reason, (TimeoutError, socket.timeout)):
            raise RuntimeError(f"Request timed out after {timeout}s") from error
        raise RuntimeError(f"Network error: {error.reason}") from error