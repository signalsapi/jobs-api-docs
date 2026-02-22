"""JobsAPI SDK exceptions."""


class JobsAPIError(Exception):
    """Base exception for JobsAPI errors."""

    def __init__(self, message: str, status_code: int | None = None, body: dict | None = None):
        self.status_code = status_code
        self.body = body or {}
        super().__init__(message)


class AuthenticationError(JobsAPIError):
    """401 - Invalid or missing API key."""


class ForbiddenError(JobsAPIError):
    """403 - Insufficient plan tier or missing permission."""


class RateLimitError(JobsAPIError):
    """429 - Rate limit or monthly quota exceeded."""

    def __init__(
        self,
        message: str,
        retry_after: int | None = None,
        status_code: int = 429,
        body: dict | None = None,
    ):
        self.retry_after = retry_after
        super().__init__(message, status_code, body)


class NotFoundError(JobsAPIError):
    """404 - Resource not found."""
