from dataclasses import dataclass

from cinepulse_bot.errors import (
    FileNotFoundError,
    GitHubRateLimitError,
    MissingGitHubTokenError,
    PermissionDeniedError,
    RepoNotFoundError,
)
from cinepulse_bot.github_client import GitHubClient
from cinepulse_bot.openai_client import OpenAIClient
from cinepulse_bot.permissions import PermissionService


@dataclass
class CommandRouter:
    github: GitHubClient
    openai: OpenAIClient
    permissions: PermissionService

    def route(self, user_id: str, content: str) -> str | None:
        if not content.startswith("#"):
            return None

        parts = content.strip().split(maxsplit=2)
        command = parts[0].lower()

        if command == "#github" and len(parts) >= 2:
            self._assert_admin(user_id)
            owner, repo = self._split_repo(parts[1])
            return self._handle_github(owner, repo)

        if command == "#repo" and len(parts) >= 2:
            owner, repo = self._split_repo(parts[1])
            return self._handle_repo(owner, repo)

        if command == "#read" and len(parts) >= 3:
            self._assert_admin(user_id)
            owner, repo = self._split_repo(parts[1])
            path = parts[2]
            return self._handle_read(owner, repo, path)

        return "命令格式错误。支持：#github owner/repo, #repo owner/repo, #read owner/repo path/to/file"

    def _assert_admin(self, user_id: str) -> None:
        if not self.permissions.is_admin(user_id):
            raise PermissionDeniedError("仅管理员可使用该命令。")

    def _handle_github(self, owner: str, repo: str) -> str:
        try:
            readme = self.github.get_readme(owner, repo)
            tree = self.github.get_tree(owner, repo)[:80]
        except MissingGitHubTokenError:
            return "GitHub token 未配置，请设置 GITHUB_TOKEN。"
        except RepoNotFoundError:
            return "仓库不存在，请检查 owner/repo 是否正确。"
        except GitHubRateLimitError:
            return "GitHub rate limit 已触发，请稍后再试。"

        prompt = (
            f"请总结仓库 {owner}/{repo}。\n\n"
            f"README:\n{readme[:10000]}\n\n"
            f"目录树(截断):\n" + "\n".join(tree)
        )
        return self.openai.summarize(prompt)

    def _handle_repo(self, owner: str, repo: str) -> str:
        try:
            meta = self.github.get_repo(owner, repo)
            readme = self.github.get_readme(owner, repo)
        except MissingGitHubTokenError:
            return "GitHub token 未配置，请设置 GITHUB_TOKEN。"
        except RepoNotFoundError:
            return "仓库不存在，请检查 owner/repo 是否正确。"
        except GitHubRateLimitError:
            return "GitHub rate limit 已触发，请稍后再试。"

        prompt = (
            f"请总结以下仓库信息：\n"
            f"名称: {meta.get('full_name')}\n"
            f"描述: {meta.get('description')}\n"
            f"Stars: {meta.get('stargazers_count')}\n"
            f"Forks: {meta.get('forks_count')}\n"
            f"README:\n{readme[:8000]}"
        )
        return self.openai.summarize(prompt)

    def _handle_read(self, owner: str, repo: str, path: str) -> str:
        try:
            content = self.github.get_file(owner, repo, path)
        except MissingGitHubTokenError:
            return "GitHub token 未配置，请设置 GITHUB_TOKEN。"
        except FileNotFoundError:
            return f"文件不存在：{path}"
        except RepoNotFoundError:
            return "仓库不存在，请检查 owner/repo 是否正确。"
        except GitHubRateLimitError:
            return "GitHub rate limit 已触发，请稍后再试。"

        prompt = f"请阅读并总结文件 {owner}/{repo}/{path} 的用途、关键逻辑和注意事项：\n\n{content[:12000]}"
        return self.openai.summarize(prompt)

    @staticmethod
    def _split_repo(repo_text: str) -> tuple[str, str]:
        if "/" not in repo_text:
            raise RepoNotFoundError("Invalid repository format")
        owner, repo = repo_text.split("/", 1)
        return owner, repo
