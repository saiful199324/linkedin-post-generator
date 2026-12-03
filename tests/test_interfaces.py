"""Exercise the public interfaces with offline OpenAI responses."""

import json
from pathlib import Path

import httpx
import pytest
from langchain_openai import ChatOpenAI
from streamlit.testing.v1 import AppTest

from main import main

ENGLISH_POST = "Start with a well-defined clinical workflow.\n\nWhat would you measure?"
BENGALI_POST = "কাজের অগ্রাধিকার ঠিক করুন।\n\nআপনার দল কীভাবে কাজ ভাগ করে?"
APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


@pytest.fixture
def fake_openai(monkeypatch):
    """Replace only the HTTP transport, keeping SDK and schema parsing in use."""
    requests = []

    def respond(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "gateway.example"
        assert request.url.path == "/v1/chat/completions"
        body = json.loads(request.content)
        requests.append(body)
        last_message = body["messages"][-1]["content"]
        response_format = body.get("response_format")
        if not response_format:
            content = BENGALI_POST if "Language: Bengali" in last_message else ENGLISH_POST
        elif response_format["json_schema"]["name"] == "TopicClassification":
            category = "Tech" if "AI in Healthcare" in last_message else "General"
            content = json.dumps({"category": category, "reason": "Main topic focus."})
        else:
            assert response_format["json_schema"]["name"] == "PostReview"
            content = json.dumps(
                {
                    "language_matches": True,
                    "relevant": True,
                    "professional": True,
                    "closing_cta": True,
                    "publish_ready": True,
                    "feedback": "",
                }
            )
        return httpx.Response(
            200,
            json={
                "id": "chatcmpl-offline",
                "object": "chat.completion",
                "created": 1,
                "model": body["model"],
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": content},
                        "finish_reason": "stop",
                    }
                ],
            },
        )

    monkeypatch.setenv("OPENAI_API_KEY", "offline-test-key")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-4.1-mini")
    monkeypatch.setenv("OPENAI_BASE_URL", "http://gateway.example/v1")
    monkeypatch.setattr("config.settings.dotenv_values", lambda *args: {})
    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        monkeypatch.setattr(
            "services.llm_service.ChatOpenAI",
            lambda **kwargs: ChatOpenAI(http_client=client, **kwargs),
        )
        yield requests


def test_cli_prints_approved_unicode_post(fake_openai, monkeypatch, capsys):
    monkeypatch.setattr(
        "sys.argv",
        ["main.py", "--topic", "Remote Work Productivity", "--language", "Bengali"],
    )
    assert main() == 0
    output = capsys.readouterr().out
    assert "Router classification: General" in output
    assert "Selected writer: General Writer Agent" in output
    assert "Validation: Passed" in output
    assert BENGALI_POST in output
    assert len(fake_openai) == 3


def test_streamlit_examples_and_regeneration(fake_openai):
    app = AppTest.from_file(APP_PATH).run()

    app.button[0].click().run()
    assert app.text_input(key="topic").value == "AI in Healthcare"
    assert app.selectbox(key="language").value == "English"
    app.button[2].click().run()
    assert not app.exception
    assert app.session_state.result["category"] == "Tech"
    assert app.code[0].value == ENGLISH_POST

    app.button[1].click().run()
    assert app.text_input(key="topic").value == "Remote Work Productivity"
    assert app.selectbox(key="language").value == "Bengali"
    assert app.code[0].value == ENGLISH_POST
    app.button[2].click().run()
    assert not app.exception
    assert app.session_state.result["category"] == "General"
    assert app.code[0].value == BENGALI_POST

    app.button[3].click().run()
    assert not app.exception
    assert app.code[0].value == BENGALI_POST
    assert len(fake_openai) == 9
