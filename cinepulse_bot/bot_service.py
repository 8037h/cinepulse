from dataclasses import dataclass

from cinepulse_bot.command_router import CommandRouter
from cinepulse_bot.errors import PermissionDeniedError
from cinepulse_bot.openai_client import OpenAIClient


@dataclass
class BotService:
    router: CommandRouter
    openai: OpenAIClient

    def handle_message(self, user_id: str, text: str) -> str:
        try:
            command_reply = self.router.route(user_id=user_id, content=text)
        except PermissionDeniedError as exc:
            return str(exc)

        if command_reply is not None:
            return command_reply

        return self._chat_reply(text)

    def _chat_reply(self, text: str) -> str:
        return self.openai.summarize(text)
