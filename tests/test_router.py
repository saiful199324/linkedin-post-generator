"""Test structured routing and user input without OpenAI calls."""

from unittest.mock import Mock

import pytest
from langchain_openai import ChatOpenAI
from pydantic import ValidationError

from agents.router_agent import RouterAgent
from schemas.models import PostRequest, TopicClassification
from services.llm_service import ModelResponseError


@pytest.mark.parametrize(
    ("topic", "category"),
    [
        ("AI in Healthcare", "Tech"),
        ("Python Programming", "Tech"),
        ("Cybersecurity", "Tech"),
        ("Remote Work Productivity", "General"),
        ("Leadership Skills", "General"),
        ("Career Development", "General"),
    ],
)
def test_router_uses_structured_model_result(topic, category):
    model = Mock(spec=ChatOpenAI)
    classifier = model.with_structured_output.return_value
    classifier.invoke.return_value = {
        "parsed": TopicClassification(category=category, reason="Semantic focus")
    }

    result = RouterAgent(model).classify(topic)

    assert isinstance(result, TopicClassification)
    assert result.category == category
    assert result.reason == "Semantic focus"
    model.with_structured_output.assert_called_once_with(
        TopicClassification, method="json_schema", strict=True, include_raw=True
    )
    assert topic in classifier.invoke.call_args.args[0][-1].content


@pytest.mark.parametrize("response", [{"category": "Other", "reason": "test"}, None])
def test_router_rejects_invalid_response(response):
    model = Mock(spec=ChatOpenAI)
    model.with_structured_output.return_value.invoke.return_value = {"parsed": response}
    with pytest.raises(ModelResponseError, match="invalid classification"):
        RouterAgent(model).classify("AI in Healthcare")


@pytest.mark.parametrize(("category", "reason"), [("Other", "test"), ("Tech", "  ")])
def test_classification_schema_rejects_invalid_fields(category, reason):
    with pytest.raises(ValidationError):
        TopicClassification(category=category, reason=reason)


@pytest.mark.parametrize(
    ("topic", "language"), [(" ", "English"), ("AI in Healthcare", "")]
)
def test_empty_request_fields(topic, language):
    with pytest.raises(ValidationError):
        PostRequest(topic=topic, language=language)
