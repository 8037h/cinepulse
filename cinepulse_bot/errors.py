class BotError(Exception):
    """Base bot error."""


class MissingGitHubTokenError(BotError):
    pass


class RepoNotFoundError(BotError):
    pass


class FileNotFoundError(BotError):
    pass


class GitHubRateLimitError(BotError):
    pass


class PermissionDeniedError(BotError):
    pass
