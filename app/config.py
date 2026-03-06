from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    bot_token: str
    webhook_secret: str = "changeme"
    api_host: str = "0.0.0.0"
    api_port: int = 8080
    database_path: str = "data/bot.db"

    model_config = {"env_file": ".env"}


settings = Settings()
