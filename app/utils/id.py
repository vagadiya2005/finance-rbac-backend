import uuid


def generate_id() -> str:
    """
    Generate a UUIDv4 string.
    Stored as TEXT in DB.
    Example: 'a3f1c5b0-2c4d-4c7a-9b51-8d9a4f0c7d11'
    """
    return str(uuid.uuid4())
