import os

from github_client import github, require_token

DEFAULT_REPO = "python-api-homework"
TARGET_TITLES = {"Homework: GitHub API", "Homework: GitHub API — Updated"}
REQUIRED_COMMENTS = ["Step 1 completed", "Step 2 completed"]


def get_owner() -> str:
    status, _, user = github("GET", "/user")
    if status != 200 or not isinstance(user, dict):
        raise RuntimeError(f"Cannot fetch authenticated user (HTTP {status}): {user}")
    return user["login"]


def find_homework_issue_number(owner: str, repo: str) -> int:
    status, _, issues = github(
        "GET",
        f"/repos/{owner}/{repo}/issues",
        params={"state": "all", "per_page": 50},
    )
    if status != 200 or not isinstance(issues, list):
        raise RuntimeError(f"Failed to list issues (HTTP {status}): {issues}")

    for issue in issues:
        if "pull_request" not in issue and issue.get("title") in TARGET_TITLES:
            return issue["number"]
    raise RuntimeError("Homework issue not found. Run 04_issues.py first.")


def main() -> None:
    require_token()
    owner = get_owner()
    repo = os.getenv("GITHUB_REPO", DEFAULT_REPO)
    issue_number = find_homework_issue_number(owner, repo)
    comments_path = f"/repos/{owner}/{repo}/issues/{issue_number}/comments"

    status, _, existing = github("GET", comments_path)
    if status != 200 or not isinstance(existing, list):
        raise RuntimeError(f"Failed to fetch comments (HTTP {status}): {existing}")

    existing_by_body = {c["body"]: c["id"] for c in existing}
    saved_ids: list[int] = []

    for text in REQUIRED_COMMENTS:
        if text in existing_by_body:
            comment_id = existing_by_body[text]
            print(f"Comment already exists (id={comment_id}): {text}")
        else:
            post_status, _, created = github("POST", comments_path, data={"body": text})
            if post_status != 201 or not isinstance(created, dict):
                raise RuntimeError(f"Failed to create comment (HTTP {post_status}): {created}")
            comment_id = created["id"]
            print(f"Created comment (id={comment_id}): {text}")
        saved_ids.append(comment_id)

    # Verify both comments exist by their IDs via GET
    verify_status, _, all_comments = github("GET", comments_path)
    assert verify_status == 200 and isinstance(all_comments, list)
    fetched_ids = {c["id"] for c in all_comments}
    for cid in saved_ids:
        assert cid in fetched_ids, f"Comment id={cid} not found in GET response"

    print(f"Verified comment IDs on issue #{issue_number}: {saved_ids}")


if __name__ == "__main__":
    main()