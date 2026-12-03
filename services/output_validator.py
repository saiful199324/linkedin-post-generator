"""Check draft structure locally and assess writing criteria with a model."""

import re

from langchain_openai import ChatOpenAI

from prompts.validation_prompt import VALIDATION_PROMPT
from schemas.models import PostRequest, PostReview


def count_paragraphs(post: str) -> int:
    """Count text blocks separated by blank lines, including CRLF input."""
    text = post.replace("\r\n", "\n").replace("\r", "\n").strip()
    return len(re.split(r"\n[^\S\n]*\n\s*", text)) if text else 0


class OutputValidator:
    """Validate cheap deterministic rules before requesting an LLM review."""

    def __init__(self, model: ChatOpenAI) -> None:
        self._reviewer = model.with_structured_output(
            PostReview, method="json_schema", strict=True, include_raw=True
        )

    def validate(self, request: PostRequest, post: str) -> tuple[bool, str]:
        """Return a pass flag and feedback that can guide a new draft."""
        paragraphs = count_paragraphs(post)
        if not 2 <= paragraphs <= 4:
            return False, f"Use 2–4 paragraphs (found {paragraphs}). Separate with blank lines."

        messages = VALIDATION_PROMPT.format_messages(
            topic=request.topic, language=request.language, post=post
        )
        response = self._reviewer.invoke(messages)
        review = response["parsed"]
        if not isinstance(review, PostReview):
            return False, "The reviewer could not verify the draft. Follow each writing rule."
        if review.passed:
            return True, ""
        return False, review.feedback or "Revise the post to meet every writing rule."
