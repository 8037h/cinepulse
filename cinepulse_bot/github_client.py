import base64
import json
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from cinepulse_bot.errors import (
    FileNotFoundError,
    GitHubRateLimitError,
    MissingGitHubTokenError,
    RepoNotFoundError,
)


@dataclass
class GitHubClient:
    token: str | None
    base_url: str = "https://api.github.com"

    def _request(self, path: str) -> Any:
        if not self.token:
            raise MissingGitHubTokenError("GITHUB_TOKEN is not configured")

        req = Request(f"{self.base_url}{path}")
        req.add_header("Authorization", f"Bearer {self.token}")
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")

        try:
            with urlopen(req, timeout=15) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except HTTPError as exc:
            if exc.code == 404:
                raise RepoNotFoundError("Repository or resource not found") from exc
            if exc.code in (403, 429):
                raise GitHubRateLimitError("GitHub API rate limit reached") from exc
            raise

    def get_repo(self, owner: str, repo: str) -> dict[str, Any]:
        return self._request(f"/repos/{owner}/{repo}")

    def get_readme(self, owner: str, repo: str) -> str:
        data = self._request(f"/repos/{owner}/{repo}/readme")
        return self._decode_content(data)

    def get_tree(self, owner: str, repo: str) -> list[str]:
        repo_data = self.get_repo(owner, repo)
        branch = repo_data.get("default_branch", "main")
        tree = self._request(f"/repos/{owner}/{repo}/git/trees/{branch}?recursive=1")
        paths = [item["path"] for item in tree.get("tree", []) if item.get("path")]
        return paths

    def get_file(self, owner: str, repo: str, path: str) -> str:
        try:
            data = self._request(f"/repos/{owner}/{repo}/contents/{path}")
        except RepoNotFoundError as exc:
            raise FileNotFoundError("File does not exist") from exc

        if isinstance(data, list):
            raise FileNotFoundError("Path is a directory")
        return self._decode_content(data)

    @staticmethod
    def _decode_content(item: dict[str, Any]) -> str:
        content = item.get("content")
        encoding = item.get("encoding")
        if not content:
            return ""
        if encoding == "base64":
            return base64.b64decode(content).decode("utf-8", errors="replace")
        return content
