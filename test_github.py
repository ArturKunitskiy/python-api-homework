import os
import unittest

from github_client import build_url, get_token, github
from models import RepoDTO, parse_repo

DEFAULT_REPO = "python-api-homework"


class RepoDTOUnitTests(unittest.TestCase):
    def test_parse_valid_repo_dto(self):
        raw = {
            "full_name": "student/python-api-homework",
            "private": True,
            "default_branch": "main",
            "html_url": "https://github.com/student/python-api-homework",
        }
        dto = parse_repo(raw)
        self.assertEqual(
            dto,
            RepoDTO(
                full_name="student/python-api-homework",
                private=True,
                default_branch="main",
                html_url="https://github.com/student/python-api-homework",
            ),
        )

    def test_parse_invalid_field_type_raises(self):
        raw = {
            "full_name": "student/python-api-homework",
            "private": "yes",
            "default_branch": "main",
            "html_url": "https://github.com/student/python-api-homework",
        }
        with self.assertRaises(TypeError):
            parse_repo(raw)

    def test_build_url_with_query_params(self):
        url = build_url("/user/repos", {"affiliation": "owner", "per_page": 20, "page": 1})
        self.assertEqual(
            url,
            "https://api.github.com/user/repos?affiliation=owner&per_page=20&page=1",
        )


class GitHubIntegrationTests(unittest.TestCase):
    @unittest.skipUnless(get_token(), "GITHUB_TOKEN is not set")
    def test_get_own_repository(self):
        user_status, _, user = github("GET", "/user")
        self.assertEqual(user_status, 200)
        owner = user["login"]
        repo_name = os.getenv("GITHUB_REPO", DEFAULT_REPO)

        status, _, payload = github("GET", f"/repos/{owner}/{repo_name}")
        self.assertEqual(status, 200)
        dto = parse_repo(payload)
        self.assertEqual(dto.full_name, f"{owner}/{repo_name}")

    @unittest.skipUnless(get_token(), "GITHUB_TOKEN is not set")
    def test_get_nonexistent_repository_returns_404(self):
        status, _, payload = github("GET", "/repos/nonexistent-owner-xyz-999/no-such-repo-999")
        self.assertEqual(status, 404)
        self.assertIsInstance(payload, dict)


if __name__ == "__main__":
    unittest.main()