from enum import Enum

class Role(str, Enum):
    """User roles exactly as they are stored in the `roles` table."""
    Viewer  = "Viewer"
    Analyst = "Analyst"
    Admin   = "Admin"


class Permission(str, Enum):
    """Permission keys exactly as they are stored in the `permissions` table."""
    create_record  = "create_record"
    read_record    = "read_record"
    update_record  = "update_record"
    delete_record  = "delete_record"
    view_analytics = "view_analytics"
    manage_users   = "manage_users"


class AuditEntity(str, Enum):
    """Entity types recorded in audit_logs.entity."""
    User            = "User"
    FinancialRecord = "FinancialRecord"

class AuditAction(str, Enum):
    Register = "REGISTER"
    Login    = "LOGIN"

    CreateUser     = "CREATE_USER"
    UpdateUser     = "UPDATE_USER"
    DeactivateUser = "DEACTIVATE_USER"

    Create     = "CREATE"
    Update     = "UPDATE"
    SoftDelete = "SOFT_DELETE"

DEFAULT_ROLE = Role.Viewer
