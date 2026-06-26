from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    OPENROUTER_API_KEY: str
    dev_db_url: str
    class Config:
        env_file =".env"

settings = Settings()
