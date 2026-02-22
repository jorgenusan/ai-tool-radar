class DomainError(Exception):
    """Base exception for domain/service errors."""

    code = "domain_error"
    status_code = 400

    def __init__(self, message: str, *, code: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        if code is not None:
            self.code = code


class NotFoundError(DomainError):
    """Raised when a requested resource does not exist."""

    code = "not_found"
    status_code = 404


class ConflictError(DomainError):
    """Raised when an operation conflicts with existing state."""

    code = "conflict"
    status_code = 409


class ProviderError(DomainError):
    """Raised when an external provider fails."""

    code = "provider_error"
    status_code = 502

