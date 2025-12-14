from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    mongodb_url: str
    database_name: str

    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 10080

    gemini_api_key: str = Field(..., alias="GEMINI_API_KEY")

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
