import os

from github_client import github, require_token

DEFAULT_REPO = "python-api-homework"
INITIAL_TITLE = "Homework: GitHub API"
UPDATED_TITLE = "Homework: GitHub API — Updated"
INITIAL_BODY = (
    "- Checked authenticated user profile\n"
    "- Listed owned repositories with pagination\n"
    "- Validated repository data with RepoDTO"
)
UPDATED_BODY = INITIAL_BODY + "\n- Updated issue title and body via PATCH"


def get_owner() -> str:
    status, _, user = github("GET", "/user")
    if status != 200 or not isinstance(user, dict):
        raise RuntimeError(f"Cannot fetch authenticated user (HTTP {status}): {user}")
    return user["login"]


def find_existing_issue(owner: str, repo: str) -> dict | None:
    status, _, issues = github(
        "GET",
        f"/repos/{owner}/{repo}/issues",
        params={"state": "all", "per_page": 50},
    )
    if status != 200 or not isinstance(issues, list):
        raise RuntimeError(f"Failed to list issues (HTTP {status}): {issues}")

    for issue in issues:
        if "pull_request" in issue:
            continue
        if issue.get("title") in {INITIAL_TITLE, UPDATED_TITLE}:
            return issue
    return None


def main() -> None:
    require_token()
    owner = get_owner()
    repo = os.getenv("GITHUB_REPO", DEFAULT_REPO)

    issue = find_existing_issue(owner, repo)
    if issue is None:
        status, _, issue = github(
            "POST",
            f"/repos/{owner}/{repo}/issues",
            data={"title": INITIAL_TITLE, "body": INITIAL_BODY},
        )
        if status != 201 or not isinstance(issue, dict):
            raise RuntimeError(f"Failed to create issue (HTTP {status}): {issue}")
        print(f"Created issue #{issue['number']} (HTTP 201)")
    else:
        print(f"Reusing existing issue #{issue['number']}")

    number = issue["number"]
    issue_path = f"/repos/{owner}/{repo}/issues/{number}"

    # Update title and body via PATCH, then verify via GET
    status, _, _ = github("PATCH", issue_path, data={"title": UPDATED_TITLE, "body": UPDATED_BODY})
    assert status == 200, f"PATCH update failed: {status}"
    status, _, fetched = github("GET", issue_path)
    assert status == 200 and fetched["title"] == UPDATED_TITLE
    print(f"Updated issue #{number}: {fetched['title']}")

    # Close issue, then verify via GET
    status, _, _ = github("PATCH", issue_path, data={"state": "closed"})
    assert status == 200, f"PATCH close failed: {status}"
    status, _, fetched = github("GET", issue_path)
    assert status == 200 and fetched["state"] == "closed"
    print(f"Closed issue #{number}: state={fetched['state']}")

    # Reopen issue, then verify final state is open
    status, _, _ = github("PATCH", issue_path, data={"state": "open"})
    assert status == 200, f"PATCH reopen failed: {status}"
    status, _, fetched = github("GET", issue_path)
    assert status == 200 and fetched["state"] == "open"
    print(f"Reopened issue #{number}: state={fetched['state']}")
    print(f"Issue URL: {fetched['html_url']}")


if __name__ == "__main__":
    main()