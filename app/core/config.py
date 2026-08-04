from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    project_name: str
    host: str
    port: int

    database_url: str
    redis_url: str

    secret_key: str
    algorithm: str
    access_token_expire_minutes: int

    ollama_base_url: str
    llm_model: str
    embedding_model: str

    minio_endpoint: str
    minio_access_key: str
    minio_secret_key: str
    minio_bucket: str

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
    )


settings = Settings()