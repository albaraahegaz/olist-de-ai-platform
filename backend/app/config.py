from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    snowflake_account: str = ""
    snowflake_user: str = ""
    snowflake_password: str = ""
    snowflake_role: str = "OLIST_APP_RO"
    snowflake_warehouse: str = "COMPUTE_WH"
    snowflake_database: str = "OLIST_DB"
    snowflake_schema: str = "GOLD"
    api_key: str = ""
    query_cache_seconds: int = 600
    cors_origins: str = "http://localhost:3000"
    groq_api_key: str = ""
    groq_model: str = "qwen/qwen3.8-27b"
    hf_token: str = ""


settings = Settings()
