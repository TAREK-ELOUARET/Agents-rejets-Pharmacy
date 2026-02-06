from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = Field(default="dev", alias="APP_ENV")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    base_url: str = Field(default="http://localhost:8000", alias="BASE_URL")

    enable_sending: bool = Field(default=False, alias="ENABLE_SENDING")

    llm_mode: str = Field(default="mock", alias="LLM_MODE")  # off|mock|openai
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")

    database_url: str = Field(default="postgresql+psycopg://app:app@localhost:5432/app", alias="DATABASE_URL")
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")

    # Email/SMS placeholders
    smtp_host: str | None = Field(default=None, alias="SMTP_HOST")
    smtp_port: int = Field(default=587, alias="SMTP_PORT")
    smtp_user: str | None = Field(default=None, alias="SMTP_USER")
    smtp_password: str | None = Field(default=None, alias="SMTP_PASSWORD")

    sms_provider: str = Field(default="mock", alias="SMS_PROVIDER")
    twilio_account_sid: str | None = Field(default=None, alias="TWILIO_ACCOUNT_SID")
    twilio_auth_token: str | None = Field(default=None, alias="TWILIO_AUTH_TOKEN")
    twilio_from_: str | None = Field(default=None, alias="TWILIO_FROM")


settings = Settings()
