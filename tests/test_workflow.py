"""Test real LangGraph edges with offline substitutes for model calls."""

from unittest.mock import Mock

import httpx
import pytest
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage
from openai import APIConnectionError, APITimeoutError

from agents.general_writer_agent import GeneralWriterAgent
from agents.router_agent import RouterAgent
from agents.tech_writer_agent import TechWriterAgent
from config.settings import ConfigurationError, Settings
from schemas.models import PostRequest, TopicClassification
from services.llm_service import ModelResponseError
from services.output_validator import OutputValidator
from workflows.linkedin_workflow import WRITER_NAMES, LinkedInWorkflow

POST = "Keep the team aligned on its priorities.\n\nWhat works for your team?"


@pytest.fixture
def components():
    router = Mock(spec=RouterAgent)
    router.classify.return_value = TopicClassification(category="Tech", reason="Focus")
    tech = Mock(spec=TechWriterAgent)
    general = Mock(spec=GeneralWriterAgent)
    tech.write.return_value = general.write.return_value = POST
    validator = Mock(spec=OutputValidator)
    validator.validate.return_value = (True, "")
    return router, tech, general, validator


@pytest.mark.parametrize(
    ("topic", "language", "category"),
    [
        ("AI in Healthcare", "English", "Tech"),
        ("Python Programming", "English", "Tech"),
        ("Cybersecurity", "Bengali", "Tech"),
        ("Remote Work Productivity", "Bengali", "General"),
        ("Leadership Skills", "English", "General"),
        ("Career Development", "Spanish", "General"),
    ],
)
def test_only_selected_writer_runs(components, topic, language, category):
    router, tech, general, validator = components
    router.classify.return_value = TopicClassification(category=category, reason="Focus")
    request = PostRequest(topic=topic, language=language)

    result = LinkedInWorkflow(*components).run(request)

    chosen, skipped = (tech, general) if category == "Tech" else (general, tech)
    router.classify.assert_called_once_with(topic)
    chosen.write.assert_called_once_with(request, "")
    skipped.write.assert_not_called()
    validator.validate.assert_called_once_with(request, POST)
    assert result["topic"] == topic
    assert result["language"] == language
    assert result["category"] == category
    assert result["classification_reason"] == "Focus"
    assert result["selected_agent"] == WRITER_NAMES[category]
    assert result["validation_passed"] is True
    assert result["retry_count"] == 0


def test_failed_review_regenerates_with_feedback(components):
    router, tech, general, validator = components
    router.classify.return_value = TopicClassification(category="General", reason="Work")
    validator.validate.side_effect = [(False, "Improve the closing question."), (True, "")]
    request = PostRequest(topic="Remote Work Productivity", language="Bengali")

    result = LinkedInWorkflow(*components).run(request)

    assert result["validation_passed"] is True
    assert result["retry_count"] == 1
    assert "error" not in result
    assert general.write.call_count == 2
    general.write.assert_called_with(request, "Improve the closing question.")
    router.classify.assert_called_once()
    tech.write.assert_not_called()


@pytest.mark.parametrize("limit", [0, 1, 2])
def test_retry_limit_ends_workflow(components, limit):
    router, tech, general, validator = components
    validator.validate.return_value = (False, "Wrong language.")
    request = PostRequest(topic="Python", language="Bengali")

    result = LinkedInWorkflow(*components, max_retries=limit).run(request)

    assert result["validation_passed"] is False
    assert result["retry_count"] == limit
    assert result["validation_feedback"] == "Wrong language."
    assert "error" in result
    assert tech.write.call_count == validator.validate.call_count == limit + 1
    router.classify.assert_called_once()
    general.write.assert_not_called()


def test_missing_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr("config.settings.dotenv_values", lambda *args: {})
    with pytest.raises(ConfigurationError, match="OPENAI_API_KEY"):
        Settings.from_env()


def test_gateway_settings_are_read_each_time(monkeypatch):
    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)
    monkeypatch.delenv("OPENAI_MODEL", raising=False)
    values = {
        "OPENAI_API_KEY": "offline-test-key",
        "OPENAI_BASE_URL": "http://127.0.0.1:31415/v1",
        "OPENAI_MODEL": "auto",
    }
    monkeypatch.setattr("config.settings.dotenv_values", lambda *args: values)

    assert Settings.from_env().model == "auto"
    values["OPENAI_MODEL"] = "gpt-oss-120b"
    settings = Settings.from_env()
    assert settings.model == "gpt-oss-120b"
    assert str(settings.base_url) == "http://127.0.0.1:31415/v1"


def test_api_connection_error_preserves_routing(components):
    _, tech, general, validator = components
    tech.write.side_effect = APIConnectionError(
        message="provider detail", request=httpx.Request("POST", "https://api.openai.com")
    )
    result = LinkedInWorkflow(*components).run(PostRequest(topic="Python", language="English"))
    assert result["error"] == (
        "Could not reach the model provider. Check its address and connection."
    )
    assert result["category"] == "Tech"
    assert "generated_post" not in result
    general.write.assert_not_called()
    validator.validate.assert_not_called()


def test_api_timeout_is_distinct_from_connection_failure(components):
    router, tech, general, validator = components
    router.classify.side_effect = APITimeoutError(
        request=httpx.Request("POST", "https://api.openai.com")
    )
    result = LinkedInWorkflow(*components).run(
        PostRequest(topic="Python", language="English")
    )
    assert result["error"] == (
        "The model request timed out. Try again or select another model."
    )
    tech.write.assert_not_called()
    general.write.assert_not_called()
    validator.validate.assert_not_called()


def test_invalid_router_result_does_not_select_a_writer(components):
    router, tech, general, validator = components
    router.classify.side_effect = ModelResponseError("Invalid classification.")
    result = LinkedInWorkflow(*components).run(PostRequest(topic="AI", language="English"))
    assert result["error"] == "Invalid classification."
    assert "category" not in result
    tech.write.assert_not_called()
    general.write.assert_not_called()
    validator.validate.assert_not_called()


@pytest.mark.parametrize("writer_class", [TechWriterAgent, GeneralWriterAgent])
def test_writer_runs_langchain_agent_with_offline_model(writer_class):
    model = FakeMessagesListChatModel(responses=[AIMessage(content=POST)])
    writer = writer_class(model)
    assert writer.write(PostRequest(topic="Team goals", language="English")) == POST
