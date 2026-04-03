PERMISSIONS = [
    ("create_record", "Create financial records"),
    ("read_record",   "Read financial records"),
    ("update_record", "Update financial records"),
    ("delete_record", "Soft-delete financial records"),
    ("view_analytics","Access dashboard analytics"),
    ("manage_users",  "Create, update, deactivate users (Admin only)"),
]


ROLE_PERMISSIONS = {
    "Viewer":  ["read_record"],
    "Analyst": ["read_record", "create_record", "update_record", "view_analytics"],
    "Admin":   [p[0] for p in PERMISSIONS],  # All permissions
}
