from app.exceptions.error_codes import ErrorCode


class AppException(Exception):
    def __init__(
        self,
        error: str,
        code: ErrorCode = ErrorCode.INTERNAL_ERROR,
        details: str | None = None,
        status_code: int = 500,
    ):
        self.error = error
        self.code = code
        self.details = details
        self.status_code = status_code
        super().__init__(error)


class UnauthorizedException(AppException):
    def __init__(
        self, error: str = "Authentication required", details: str | None = None
    ):
        super().__init__(error, ErrorCode.UNAUTHORIZED, details, 401)


class InvalidTokenException(AppException):
    def __init__(self, details: str | None = None):
        super().__init__(
            "Invalid or expired token", ErrorCode.INVALID_TOKEN, details, 401
        )


class ForbiddenException(AppException):
    def __init__(self, permission: str | None = None):
        detail = f"Missing permission: {permission}" if permission else None
        super().__init__("Access forbidden", ErrorCode.FORBIDDEN, detail, 403)


class NotFoundException(AppException):
    def __init__(self, resource: str = "Resource", identifier: str | None = None):
        detail = f"{resource} '{identifier}' does not exist" if identifier else None
        super().__init__(f"{resource} not found", ErrorCode.NOT_FOUND, detail, 404)


class AlreadyExistsException(AppException):
    def __init__(self, resource: str = "Resource", field: str | None = None):
        detail = f"{field} is already taken" if field else None
        super().__init__(
            f"{resource} already exists", ErrorCode.ALREADY_EXISTS, detail, 409
        )


class InvalidCredentialsException(AppException):
    def __init__(self):
        super().__init__(
            error="Invalid email or password",
            code=ErrorCode.INVALID_CREDENTIALS,
            details=None,  # Never hint which field was wrong — security best practice
            status_code=401,
        )


class InvalidInputException(AppException):
    def __init__(self, details: str):
        super().__init__("Invalid input", ErrorCode.INVALID_INPUT, details, 422)


class InsufficientFundsException(AppException):
    def __init__(self, available: str, required: str):
        super().__init__(
            "Insufficient funds",
            ErrorCode.INSUFFICIENT_FUNDS,
            f"Available: {available}, Required: {required}",
            400,
        )


class AccountInactiveException(AppException):
    def __init__(self):
        super().__init__(
            "Account is deactivated", ErrorCode.ACCOUNT_INACTIVE, None, 403
        )
