from app.values.constants import Permission, Role

PERMISSIONS = [
    (Permission.create_record.value,  "Create financial records"),
    (Permission.read_record.value,    "Read financial records"),
    (Permission.update_record.value,  "Update financial records"),
    (Permission.delete_record.value,  "Soft-delete financial records"),
    (Permission.view_analytics.value, "Access dashboard analytics"),
    (Permission.manage_users.value,   "Create, update, deactivate users (Admin only)"),
]


ROLE_PERMISSIONS = {
    Role.Viewer.value:  [Permission.read_record.value],
    Role.Analyst.value: [
        Permission.read_record.value,
        Permission.create_record.value,
        Permission.update_record.value,
        Permission.view_analytics.value,
    ],
    Role.Admin.value: [p[0] for p in PERMISSIONS],  # All permissions
}
