class AppError(Exception):
    def __init__(self, status: int, message: str, code: str = "BUSINESS_ERROR"):
        self.status, self.message, self.code = status, message, code


def require(condition, message="Forbidden", status=403):
    if not condition:
        raise AppError(status, message)
