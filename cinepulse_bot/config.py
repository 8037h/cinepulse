import os
from dataclasses import dataclass
from typing import Set


def _parse_user_ids(raw: str | None) -> Set[str]:
    if not raw:
        return set()
    return {part.strip() for part in raw.split(",") if part.strip()}


@dataclass(frozen=True)
class Settings:
    openai_api_key: str | None
    openai_base_url: str
    openai_model: str
    github_token: str | None
    owner_user_ids: Set[str]
    admin_user_ids: Set[str]

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            openai_base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            github_token=os.getenv("GITHUB_TOKEN"),
            owner_user_ids=_parse_user_ids(os.getenv("OWNER_USER_IDS")),
            admin_user_ids=_parse_user_ids(os.getenv("ADMIN_USER_IDS")),
        )
