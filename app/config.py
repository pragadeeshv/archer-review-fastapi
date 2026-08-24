from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DB_HOST: str = "127.0.0.1"
    DB_PORT: int = 3306
    DB_DATABASE: str = "homestead"
    DB_USERNAME: str = "homestead"
    DB_PASSWORD: str = "secret"
    DB_SSL_CA: Optional[str] = Field(default=None, alias="MYSQL_ATTR_SSL_CA")

    NVIDIA_API_KEY: str = ""
    NVIDIA_MODEL: str = "nvidia/llama-3.3-nemotron-super-49b-v1.5"
    NVIDIA_LLM_TIMEOUT: int = 300

    TELEGRAM_BOT_TOKEN: str = ""
    GITHUB_TOKEN: str = ""

    # Total wall-clock budget for a single sub-agent invocation (seconds).
    # Each sub-agent may make multiple LLM calls internally, so this must be
    # larger than NVIDIA_LLM_TIMEOUT.
    AGENT_INVOKE_TIMEOUT: int = 360

    @property
    def database_url(self) -> str:
        return (
            f"mysql+asyncmy://{self.DB_USERNAME}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_DATABASE}"
            f"?charset=utf8mb4"
        )

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
        "populate_by_name": True,
    }


settings = Settings()
