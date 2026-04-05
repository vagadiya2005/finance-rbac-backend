from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Finance Data Processing & Access Control"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool 
    ENVIRONMENT: str 
    DATABASE_URL: str
    JWT_SECRET_KEY: str 
    JWT_ALGORITHM: str
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int 
    BCRYPT_ROUNDS: int 
    DEFAULT_PAGE_LIMIT: int = 20
    MAX_PAGE_LIMIT: int = 100
    PORT: int = 8000

    class Config:
        env_file = ".env"

settings = Settings()
