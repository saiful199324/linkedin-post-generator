"""Check the paragraph rule and structured model review."""

from unittest.mock import Mock

import pytest
from langchain_openai import ChatOpenAI

from schemas.models import PostRequest, PostReview
from services.output_validator import OutputValidator, count_paragraphs

REQUEST = PostRequest(topic="Remote Work Productivity", language="Bengali")
POST = "কাজের অগ্রাধিকার ঠিক করুন।\n\nআপনার দল কীভাবে কাজ ভাগ করে?"


@pytest.mark.parametrize(
    ("post", "count"),
    [("", 0), ("one\nwrap", 1), (POST, 2), ("one\r\n \r\ntwo\n\n\nthree", 3)],
)
def test_paragraph_count(post, count):
    assert count_paragraphs(post) == count


@pytest.mark.parametrize("post", ["Only one paragraph.", "1\n\n2\n\n3\n\n4\n\n5"])
def test_invalid_paragraph_count_skips_model(post):
    model = Mock(spec=ChatOpenAI)
    passed, feedback = OutputValidator(model).validate(REQUEST, post)
    assert passed is False
    assert "2–4 paragraphs" in feedback
    model.with_structured_output.return_value.invoke.assert_not_called()


@pytest.mark.parametrize(
    "failed_check",
    [None, "language_matches", "relevant", "professional", "closing_cta", "publish_ready"],
)
def test_review_requires_every_check(failed_check):
    model = Mock(spec=ChatOpenAI)
    checks = dict.fromkeys(
        ("language_matches", "relevant", "professional", "closing_cta", "publish_ready"),
        True,
    )
    if failed_check:
        checks[failed_check] = False
    feedback = "Rewrite the draft." if failed_check else ""
    reviewer = model.with_structured_output.return_value
    reviewer.invoke.return_value = {"parsed": PostReview(**checks, feedback=feedback)}

    assert OutputValidator(model).validate(REQUEST, POST) == (not failed_check, feedback)
    review_input = reviewer.invoke.call_args.args[0][-1].content
    assert REQUEST.language in review_input
    assert POST in review_input


def test_unparseable_review_cannot_pass():
    model = Mock(spec=ChatOpenAI)
    model.with_structured_output.return_value.invoke.return_value = {"parsed": None}
    passed, feedback = OutputValidator(model).validate(REQUEST, POST)
    assert passed is False
    assert feedback
