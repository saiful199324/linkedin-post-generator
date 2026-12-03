"""Fields passed between the LangGraph nodes."""

from typing import NotRequired, TypedDict

from schemas.models import Category


class WorkflowState(TypedDict):
    """Input fields stay available while nodes return incremental updates."""

    topic: str
    language: str
    retry_count: int
    category: NotRequired[Category]
    classification_reason: NotRequired[str]
    selected_agent: NotRequired[str]
    generated_post: NotRequired[str]
    validation_passed: NotRequired[bool | None]
    validation_feedback: NotRequired[str]
    error: NotRequired[str]
