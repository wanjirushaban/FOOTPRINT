from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://footprint_user:footprint_pass@localhost:5432/footprint_db"
    secret_key: str = "change-this-to-a-random-secret-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    hibp_api_key: str = ""
    github_token: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
