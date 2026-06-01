class AppError(Exception):
    """Base application error."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class NotFoundError(AppError):
    pass


class ConflictError(AppError):
    pass


class BadRequestError(AppError):
    pass
