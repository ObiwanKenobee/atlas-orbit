from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "ATLAS ORBIT"
    debug: bool = False
    secret_key: str = "change-me-in-production-use-env-var"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    database_url: str = "sqlite+aiosqlite:///./atlas_orbit.db"
    simulation_tick_interval: float = 1.0  # seconds per sim tick

    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()
