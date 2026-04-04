"""
app/values/constants.py
=======================
SINGLE SOURCE OF TRUTH for every domain constant in the system.

Rules:
  - Import from here in every layer (route, service, repo, schema).
  - NEVER inline role names, action strings, entity names, or
    permission keys as raw string literals anywhere else.
"""

from enum import Enum


# ── Roles ─────────────────────────────────────────────────────────────────
class Role(str, Enum):
    """User roles exactly as they are stored in the `roles` table."""
    Viewer  = "Viewer"
    Analyst = "Analyst"
    Admin   = "Admin"


# ── Permissions ───────────────────────────────────────────────────────────
class Permission(str, Enum):
    """Permission keys exactly as they are stored in the `permissions` table."""
    create_record  = "create_record"
    read_record    = "read_record"
    update_record  = "update_record"
    delete_record  = "delete_record"
    view_analytics = "view_analytics"
    manage_users   = "manage_users"


# ── Audit log — entity names ───────────────────────────────────────────────
class AuditEntity(str, Enum):
    """Entity types recorded in audit_logs.entity."""
    User            = "User"
    FinancialRecord = "FinancialRecord"


# ── Audit log — action names ───────────────────────────────────────────────
class AuditAction(str, Enum):
    """Action types recorded in audit_logs.action."""
    # Auth
    Register = "REGISTER"
    Login    = "LOGIN"

    # User management
    CreateUser     = "CREATE_USER"
    UpdateUser     = "UPDATE_USER"
    DeactivateUser = "DEACTIVATE_USER"

    # Financial records
    Create     = "CREATE"
    Update     = "UPDATE"
    SoftDelete = "SOFT_DELETE"


# ── Defaults ───────────────────────────────────────────────────────────────
DEFAULT_ROLE = Role.Viewer
