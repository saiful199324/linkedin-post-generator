"""Pydantic models for request data and the LLM's structured output."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

Category = Literal["Tech", "General"]


class PostRequest(BaseModel):
    """Normalize input and reject blank fields before calling the model."""

    model_config = ConfigDict(str_strip_whitespace=True)

    topic: str = Field(min_length=1, description="LinkedIn post topic")
    language: str = Field(min_length=1, description="Requested output language")


class TopicClassification(BaseModel):
    """The only two routing categories and a user-visible explanation."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    category: Category
    reason: str = Field(description="One short sentence explaining the category")

    @field_validator("reason")
    @classmethod
    def check_reason(cls, reason: str) -> str:
        """Require a usable explanation after parsing the provider response."""
        if not reason:
            raise ValueError("Classification reason is empty.")
        return reason


class PostReview(BaseModel):
    """Individual checks from the review model plus actionable feedback."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    language_matches: bool
    relevant: bool
    professional: bool
    closing_cta: bool
    publish_ready: bool = Field(
        description="Short paragraphs, clean copy, and no apparent invented claims"
    )
    feedback: str = Field(description="Specific changes needed, or empty on success")

    @property
    def passed(self) -> bool:
        """A post must pass every review criterion."""
        return all(
            (
                self.language_matches,
                self.relevant,
                self.professional,
                self.closing_cta,
                self.publish_ready,
            )
        )
