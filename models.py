from dataclasses import dataclass


@dataclass(frozen=True)
class RepoDTO:
    full_name: str
    private: bool
    default_branch: str
    html_url: str


def parse_repo(data: dict) -> RepoDTO:
    if not isinstance(data, dict):
        raise TypeError("Repository payload must be a dict")

    full_name = data.get("full_name")
    private = data.get("private")
    default_branch = data.get("default_branch")
    html_url = data.get("html_url")

    if not isinstance(full_name, str) or not full_name:
        raise TypeError("Field 'full_name' must be a non-empty str")
    if not isinstance(private, bool):
        raise TypeError("Field 'private' must be a bool")
    if not isinstance(default_branch, str) or not default_branch:
        raise TypeError("Field 'default_branch' must be a non-empty str")
    if not isinstance(html_url, str) or not html_url:
        raise TypeError("Field 'html_url' must be a non-empty str")

    return RepoDTO(
        full_name=full_name,
        private=private,
        default_branch=default_branch,
        html_url=html_url,
    )