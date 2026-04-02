from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Finance Data Processing & Access Control"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool 
    ENVIRONMENT: str 

    # Database
    DATABASE_URL: str

    # JWT — payload contains ONLY user_id (not roles/permissions)
    # Rationale: Storing roles in JWT leads to stale authorization if permissions change mid-session.
    # By keeping the JWT minimal (only user_id), we force a DB lookup on every request,
    # ensuring real-time, consistent RBAC enforcement.
    JWT_SECRET_KEY: str 
    JWT_ALGORITHM: str
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int 

    # Security
    BCRYPT_ROUNDS: int 

    # Pagination defaults
    DEFAULT_PAGE_LIMIT: int = 20
    MAX_PAGE_LIMIT: int = 100
    PORT: int = 8000

    class Config:
        env_file = ".env"


settings = Settings()
