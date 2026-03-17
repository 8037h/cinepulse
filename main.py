from cinepulse_bot.bot_service import BotService
from cinepulse_bot.command_router import CommandRouter
from cinepulse_bot.config import Settings
from cinepulse_bot.github_client import GitHubClient
from cinepulse_bot.openai_client import OpenAIClient
from cinepulse_bot.permissions import PermissionService


def build_bot() -> BotService:
    settings = Settings.from_env()
    permissions = PermissionService(settings)
    github = GitHubClient(token=settings.github_token)
    openai = OpenAIClient(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
        model=settings.openai_model,
    )
    router = CommandRouter(github=github, openai=openai, permissions=permissions)
    return BotService(router=router, openai=openai)


def process_message(user_id: str, message: str) -> str:
    return build_bot().handle_message(user_id=user_id, text=message)


if __name__ == "__main__":
    bot = build_bot()
    print("CinePulse bot started. Type messages as '<user_id> <content>'")
    while True:
        try:
            raw = input("> ").strip()
        except EOFError:
            break
        if not raw:
            continue
        uid, _, msg = raw.partition(" ")
        print(bot.handle_message(uid, msg))
