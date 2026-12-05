from github_client import github, require_token

PER_PAGE = 20
MAX_PAGES = 5


def main() -> None:
    require_token()
    repos_by_name: dict[str, dict] = {}

    for page in range(1, MAX_PAGES + 1):
        status, _, payload = github(
            "GET",
            "/user/repos",
            params={"affiliation": "owner", "per_page": PER_PAGE, "page": page},
        )
        if status != 200 or not isinstance(payload, list):
            raise RuntimeError(f"Failed to fetch repos on page {page} (HTTP {status}): {payload}")

        for repo in payload:
            full_name = repo.get("full_name")
            if isinstance(full_name, str):
                repos_by_name[full_name] = repo

        # Stop early when the last page is incomplete
        if len(payload) < PER_PAGE:
            break

    all_repos = list(repos_by_name.values())
    private_count = sum(1 for r in all_repos if r.get("private") is True)
    public_count = len(all_repos) - private_count
    newest_five = sorted(all_repos, key=lambda r: r.get("created_at", ""), reverse=True)[:5]

    print("=== Owned Repositories Summary ===")
    print(f"Total  : {len(all_repos)}")
    print(f"Public : {public_count}")
    print(f"Private: {private_count}")
    print("\n5 Newest Repositories:")
    for repo in newest_five:
        visibility = "private" if repo.get("private") else "public"
        print(f"- {repo['full_name']} ({visibility}) | created_at: {repo.get('created_at')}")


if __name__ == "__main__":
    main()