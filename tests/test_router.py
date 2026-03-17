from cinepulse_bot.bot_service import BotService
from cinepulse_bot.command_router import CommandRouter
from cinepulse_bot.errors import MissingGitHubTokenError


class FakeGitHub:
    def get_readme(self, owner, repo):
        return "# title"

    def get_tree(self, owner, repo):
        return ["README.md"]

    def get_repo(self, owner, repo):
        return {"full_name": f"{owner}/{repo}", "description": "desc", "stargazers_count": 1, "forks_count": 2}

    def get_file(self, owner, repo, path):
        return "print('ok')"


class NoTokenGitHub(FakeGitHub):
    def get_repo(self, owner, repo):
        raise MissingGitHubTokenError()


class FakeOpenAI:
    def summarize(self, prompt: str) -> str:
        return "summary"


class FakePerm:
    def __init__(self, admin=True):
        self.admin = admin

    def is_admin(self, user_id: str) -> bool:
        return self.admin


def test_normal_chat_goes_to_chat_handler():
    svc = BotService(CommandRouter(FakeGitHub(), FakeOpenAI(), FakePerm()), FakeOpenAI())
    assert svc.handle_message("u1", "hello") == "summary"


def test_admin_command_works():
    svc = BotService(CommandRouter(FakeGitHub(), FakeOpenAI(), FakePerm(admin=True)), FakeOpenAI())
    assert svc.handle_message("u1", "#github o/r") == "summary"


def test_non_admin_cannot_use_github():
    svc = BotService(CommandRouter(FakeGitHub(), FakeOpenAI(), FakePerm(admin=False)), FakeOpenAI())
    assert "仅管理员" in svc.handle_message("u2", "#github o/r")


def test_token_not_configured_message():
    svc = BotService(CommandRouter(NoTokenGitHub(), FakeOpenAI(), FakePerm(admin=True)), FakeOpenAI())
    assert "token 未配置" in svc.handle_message("u1", "#repo o/r")


def test_chat_returns_friendly_message_when_openai_key_missing():
    from cinepulse_bot.openai_client import OpenAIClient

    svc = BotService(
        CommandRouter(FakeGitHub(), FakeOpenAI(), FakePerm()),
        OpenAIClient(api_key=None, base_url="https://api.openai.com/v1", model="gpt-4.1-mini"),
    )
    assert "未配置 OPENAI_API_KEY" in svc.handle_message("u1", "你好")
