import os

from github_client import github, require_token
from models import parse_repo

DEFAULT_REPO = "python-api-homework"


def get_owner() -> str:
    status, _, user = github("GET", "/user")
    if status != 200 or not isinstance(user, dict):
        raise RuntimeError(f"Cannot fetch authenticated user (HTTP {status}): {user}")
    return user["login"]


def main() -> None:
    require_token()
    owner = get_owner()
    repo_name = os.getenv("GITHUB_REPO", DEFAULT_REPO)

    status, _, payload = github("GET", f"/repos/{owner}/{repo_name}")
    if status == 404:
        print(f"Repository '{owner}/{repo_name}' not found. Attempting to create...")
        create_status, _, create_payload = github(
            "POST",
            "/user/repos",
            data={
                "name": repo_name,
                "private": True,
                "auto_init": True,
                "description": "Homework repository for GitHub REST API",
            },
        )
        if create_status == 201:
            payload = create_payload
            print("Repository created successfully (HTTP 201).")
        else:
            raise RuntimeError(
                f"Could not create repository (HTTP {create_status}): {create_payload}. "
                "Create it manually on GitHub or check token permissions."
            )
    elif status == 200:
        print(f"Repository '{owner}/{repo_name}' already exists (HTTP 200).")
    else:
        raise RuntimeError(f"Unexpected status (HTTP {status}): {payload}")

    dto = parse_repo(payload)
    print("\n=== Parsed RepoDTO ===")
    print(dto)


if __name__ == "__main__":
    main()