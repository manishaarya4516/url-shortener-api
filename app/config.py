from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day

    BASE_URL: str = "http://localhost:8000"

    # optional redis
    REDIS_URL: str = "redis://localhost:6379"
    USE_REDIS: bool = False

    class Config:
        env_file = ".env"


settings = Settings()
