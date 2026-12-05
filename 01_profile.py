from github_client import get_token, github


def main() -> None:
    if not get_token():
        print("GITHUB_TOKEN is not configured.")
        print("Set it in PyCharm: Run -> Edit Configurations -> Environment variables.")
        print('Or in PowerShell: $env:GITHUB_TOKEN="<your_token>"')
        return

    status, _, payload = github("GET", "/user")
    if status != 200 or not isinstance(payload, dict):
        print(f"Failed to fetch profile (HTTP {status}): {payload}")
        return

    login = payload.get("login")
    user_id = payload.get("id")
    public_repos = payload.get("public_repos")
    html_url = payload.get("html_url")

    assert isinstance(login, str), "login must be str"
    assert isinstance(user_id, int) and not isinstance(user_id, bool), "id must be int"
    assert isinstance(public_repos, int) and not isinstance(public_repos, bool), "public_repos must be int"
    assert isinstance(html_url, str), "html_url must be str"

    print("=== GitHub Profile Report ===")
    print(f"Login       : {login} ({type(login).__name__})")
    print(f"ID          : {user_id} ({type(user_id).__name__})")
    print(f"Public repos: {public_repos} ({type(public_repos).__name__})")
    print(f"Profile URL : {html_url} ({type(html_url).__name__})")


if __name__ == "__main__":
    main()