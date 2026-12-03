"""Load and validate settings without displaying credentials."""

import os
from pathlib import Path

from dotenv import dotenv_values
from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field, SecretStr, ValidationError


class ConfigurationError(Exception):
    """A setting needs attention before OpenAI can be called."""


class Settings(BaseModel):
    """Typed environment settings for one workflow."""

    model_config = ConfigDict(str_strip_whitespace=True)

    api_key: SecretStr
    model: str = Field(default="gpt-4.1-mini", min_length=1)
    base_url: AnyHttpUrl | None = None
    router_temperature: float = Field(default=0, ge=0, le=2)
    writer_temperature: float = Field(default=0.7, ge=0, le=2)
    request_timeout: float = Field(default=45, gt=0, le=300)
    max_retries: int = Field(default=2, ge=0, le=2)

    @classmethod
    def from_env(cls) -> "Settings":
        """Read the project .env and prefer existing environment variables."""
        # Streamlit runs multiple requests in one process. Read the file each
        # time so an edit is visible without leaving old values in os.environ.
        env_file = Path(__file__).resolve().parents[1] / ".env"
        values = {**dotenv_values(env_file), **os.environ}
        api_key = (values.get("OPENAI_API_KEY") or "").strip()
        if not api_key:
            raise ConfigurationError("Set OPENAI_API_KEY in .env to generate a post.")

        try:
            return cls.model_validate(
                {
                    "api_key": api_key,
                    "model": values.get("OPENAI_MODEL", "gpt-4.1-mini"),
                    "base_url": values.get("OPENAI_BASE_URL")
                    or values.get("OPENAI_API_BASE")
                    or None,
                    "router_temperature": values.get("ROUTER_TEMPERATURE", "0"),
                    "writer_temperature": values.get("WRITER_TEMPERATURE", "0.7"),
                    "request_timeout": values.get("OPENAI_TIMEOUT_SECONDS", "45"),
                    "max_retries": values.get("MAX_RETRIES", "2"),
                }
            )
        except ValidationError:
            raise ConfigurationError(
                "Check the model, API base URL, temperatures (0–2), "
                "request timeout, and MAX_RETRIES (0–2) in your configuration."
            ) from None
