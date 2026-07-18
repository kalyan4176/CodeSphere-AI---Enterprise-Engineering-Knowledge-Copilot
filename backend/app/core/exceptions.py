class ApplicationError(Exception):
    """Base exception for all application-level errors."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class EntityNotFoundError(ApplicationError):
    """Raised when a requested resource is not found."""

    def __init__(self, message: str):
        super().__init__(message, status_code=404)


class EntityAlreadyExistsError(ApplicationError):
    """Raised when trying to create a resource that already exists."""

    def __init__(self, message: str):
        super().__init__(message, status_code=409)


class AuthenticationError(ApplicationError):
    """Raised when authentication fails."""

    def __init__(self, message: str = "Invalid credentials"):
        super().__init__(message, status_code=401)
