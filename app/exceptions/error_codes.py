from enum import Enum

class ErrorCode(str, Enum):
    # Auth
    INVALID_TOKEN        = "INVALID_TOKEN"
    TOKEN_EXPIRED        = "TOKEN_EXPIRED"
    UNAUTHORIZED         = "UNAUTHORIZED"

    # Authorization
    FORBIDDEN            = "FORBIDDEN"
    PERMISSION_DENIED    = "PERMISSION_DENIED"

    # Resources
    NOT_FOUND            = "NOT_FOUND"
    ALREADY_EXISTS       = "ALREADY_EXISTS"

    # Validation
    VALIDATION_ERROR     = "VALIDATION_ERROR"
    INVALID_INPUT        = "INVALID_INPUT"

    # Business Logic
    INSUFFICIENT_FUNDS   = "INSUFFICIENT_FUNDS"
    ACCOUNT_INACTIVE     = "ACCOUNT_INACTIVE"
    RECORD_DELETED       = "RECORD_DELETED"

    # System
    INTERNAL_ERROR       = "INTERNAL_ERROR"
    DATABASE_ERROR       = "DATABASE_ERROR"
    SERVICE_UNAVAILABLE  = "SERVICE_UNAVAILABLE"