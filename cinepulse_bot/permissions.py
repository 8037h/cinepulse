from dataclasses import dataclass

from cinepulse_bot.config import Settings


@dataclass
class PermissionService:
    settings: Settings

    def is_owner(self, user_id: str) -> bool:
        return user_id in self.settings.owner_user_ids

    def is_admin(self, user_id: str) -> bool:
        return self.is_owner(user_id) or user_id in self.settings.admin_user_ids
