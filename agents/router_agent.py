"""Classify topics using the language model's understanding of their focus."""

from langchain_openai import ChatOpenAI

from prompts.router_prompt import ROUTER_PROMPT
from schemas.models import TopicClassification
from services.llm_service import ModelResponseError


class RouterAgent:
    """Return a typed category and reason for LangGraph to route on."""

    def __init__(self, model: ChatOpenAI) -> None:
        # The provider enforces the schema. Pydantic creates the Python object.
        self._classifier = model.with_structured_output(
            TopicClassification, method="json_schema", strict=True, include_raw=True
        )

    def classify(self, topic: str) -> TopicClassification:
        messages = ROUTER_PROMPT.format_messages(topic=topic)
        response = self._classifier.invoke(messages)
        classification = response["parsed"]
        if not isinstance(classification, TopicClassification):
            raise ModelResponseError(
                "The Router Agent returned an invalid classification."
            )
        return classification
