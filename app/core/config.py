from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str

    jwt_secret_key:str = "dev-secret-change-in-prod"
    jwt_algorithm:str = "HS256"
    jwt_access_token_expire_minutes: int = 60

    chatbot_api_url: str = "https://api.groq.com/openai/v1/chat/completions"
    chatbot_api_key: str | None = None
    chatbot_model: str = "openai/gpt-oss-20b"
    chatbot_timeout: float = 20.0

    @property
    def DATABASE_URL(self) -> str:
        return self.database_url


settings = Settings()