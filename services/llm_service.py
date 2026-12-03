"""Create OpenAI chat models and translate provider errors for the interfaces."""

from httpx import Timeout
from langchain_openai import ChatOpenAI
from openai import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    AuthenticationError,
    PermissionDeniedError,
    RateLimitError,
)

from config.settings import Settings


class ModelResponseError(Exception):
    """A model response could not be used by the current step."""


class LLMService:
    """Share model settings and credentials across the workflow's components."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def create_model(self, temperature: float) -> ChatOpenAI:
        """Keep transport retry behavior separate from graph regeneration."""
        base_url = self._settings.base_url
        timeout = self._settings.request_timeout
        return ChatOpenAI(
            model=self._settings.model,
            api_key=self._settings.api_key,
            base_url=str(base_url) if base_url else None,
            temperature=temperature,
            use_responses_api=False,
            timeout=Timeout(timeout, connect=min(timeout, 5)),
            max_retries=0,
        )


def model_error_message(error: APIError | ModelResponseError) -> str:
    """Return a fixed message for SDK errors, which can include sensitive data."""
    if isinstance(error, ModelResponseError):
        return str(error)
    if isinstance(error, (AuthenticationError, PermissionDeniedError)):
        return "The model provider denied access. Check the API key and model permissions."
    if isinstance(error, APITimeoutError):
        return "The model request timed out. Try again or select another model."
    if isinstance(error, APIConnectionError):
        return "Could not reach the model provider. Check its address and connection."
    if isinstance(error, RateLimitError):
        return "The model provider limited the request. Check your API usage limits."
    return "The model provider could not complete the request. Check your model settings."
