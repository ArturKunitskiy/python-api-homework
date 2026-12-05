import base64
import os
from datetime import date

from github_client import github, require_token

DEFAULT_REPO = "python-api-homework"
FILE_PATH = "notes/homework.txt"


def get_owner() -> str:
    status, _, user = github("GET", "/user")
    if status != 200 or not isinstance(user, dict):
        raise RuntimeError(f"Cannot fetch authenticated user (HTTP {status}): {user}")
    return user["login"]


def main() -> None:
    require_token()
    owner = get_owner()
    repo = os.getenv("GITHUB_REPO", DEFAULT_REPO)
    endpoint = f"/repos/{owner}/{repo}/contents/{FILE_PATH}"

    expected_text = (
        f"Login: {owner}\n"
        f"Course: Python Backend Advanced\n"
        f"Date: {date.today().isoformat()}\n"
    )
    encoded_content = base64.b64encode(expected_text.encode("utf-8")).decode("ascii")

    # Check if file already exists to retrieve its SHA for updating
    get_status, _, existing = github("GET", endpoint)
    payload: dict[str, str] = {
        "message": f"Update {FILE_PATH}" if get_status == 200 else f"Create {FILE_PATH}",
        "content": encoded_content,
    }
    if get_status == 200 and isinstance(existing, dict) and "sha" in existing:
        payload["sha"] = existing["sha"]

    put_status, _, put_data = github("PUT", endpoint, data=payload)
    if put_status not in (200, 201) or not isinstance(put_data, dict):
        raise RuntimeError(f"Failed to write file (HTTP {put_status}): {put_data}")

    # Read back and verify decoded Base64 content
    verify_status, _, file_data = github("GET", endpoint)
    assert verify_status == 200 and isinstance(file_data, dict)
    decoded_text = base64.b64decode(file_data["content"]).decode("utf-8")
    assert decoded_text == expected_text, "Decoded file content does not match expected text"

    print(f"File '{FILE_PATH}' verified successfully (HTTP {put_status}).")
    print(f"File URL: {file_data['html_url']}")


if __name__ == "__main__":
    main()