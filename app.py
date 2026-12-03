"""Streamlit demonstration for the shared LinkedIn generation workflow."""

from time import perf_counter

import streamlit as st
from pydantic import ValidationError

from config.settings import ConfigurationError, Settings
from schemas.models import PostRequest
from services.output_validator import count_paragraphs
from workflows.linkedin_workflow import build_workflow
from workflows.state import WorkflowState

TITLE = "AI-Powered LinkedIn Post Generator"
LANGUAGES = (
    "English", "Bengali", "Spanish", "French", "German", "Hindi", "Arabic", "Custom"
)


def load_example(topic: str, language: str) -> None:
    """Update widget state before Streamlit renders the next run."""
    st.session_state.topic = topic
    st.session_state.language = language


def generate(topic: str, language: str) -> None:
    """Save the latest completed run so it survives widget interactions."""
    try:
        request = PostRequest(topic=topic, language=language)
        settings = Settings.from_env()
    except ValidationError:
        st.error("Enter a non-empty topic and language.")
        return
    except ConfigurationError as error:
        st.error(str(error))
        return

    started = perf_counter()
    with st.spinner("Classifying the topic, writing the post, and checking the draft…"):
        st.session_state.result = build_workflow(settings).run(request)
    st.session_state.elapsed = perf_counter() - started


def show_path(category: str | None = None, passed: bool | None = None) -> None:
    """Highlight the selected branch using a responsive diagram."""
    tech = "selected" if category == "Tech" else ""
    general = "selected" if category == "General" else ""
    routed = "selected" if category else ""
    reviewed = "selected" if passed is not None else ""
    final = "selected" if passed else ""
    st.html(
        f"""
        <style>
        .post-flow {{
            display: grid;
            grid-template-columns: 1fr auto 1fr auto 1.25fr auto 1fr auto 1fr;
            align-items: center;
            gap: .35rem;
            margin: .5rem 0 1rem;
            text-align: center;
        }}
        .post-flow span.step {{
            display: block;
            border: 1px solid rgba(127, 127, 127, .45);
            border-radius: .55rem;
            padding: .55rem .3rem;
            font-size: .9rem;
        }}
        .post-flow .selected {{
            background: rgba(38, 132, 255, .17);
            border-color: #2684ff;
            font-weight: 650;
        }}
        .post-flow .choices {{ display: grid; gap: .35rem; }}
        @media (max-width: 640px) {{
            .post-flow {{ grid-template-columns: 1fr; }}
            .post-flow .arrow {{ transform: rotate(90deg); }}
        }}
        </style>
        <div class="post-flow" aria-label="LinkedIn post workflow">
            <span class="step selected">User Input</span>
            <span class="arrow" aria-hidden="true">→</span>
            <span class="step {routed}">Router Agent</span>
            <span class="arrow" aria-hidden="true">→</span>
            <div class="choices">
                <span class="step {tech}">Tech Writer Agent</span>
                <span class="step {general}">General Writer Agent</span>
            </div>
            <span class="arrow" aria-hidden="true">→</span>
            <span class="step {reviewed}">Output Validator</span>
            <span class="arrow" aria-hidden="true">→</span>
            <span class="step {final}">Final Post</span>
        </div>
        """
    )


def show_result(result: WorkflowState) -> None:
    """Display execution details even when a draft fails validation."""
    st.subheader("Routing details")
    st.text(f"Topic: {result['topic']}\nLanguage: {result['language']}")
    category = result.get("category")
    if category:
        st.text(
            f"Category: {category}\nSelected writer: {result['selected_agent']}\n"
            f"Reason: {result['classification_reason']}"
        )
    passed = result.get("validation_passed")
    status = {True: "Passed", False: "Failed", None: "Incomplete"}[passed]
    st.caption(
        f"Validation: {status} · {st.session_state.elapsed:.2f} s · "
        f"{result['retry_count']} regenerations"
    )
    show_path(category, passed)

    if "error" in result:
        st.warning(result["error"])
        if result.get("validation_feedback"):
            st.text(result["validation_feedback"])
    if passed:
        post = result["generated_post"]
        st.subheader("LinkedIn post")
        st.caption(f"{count_paragraphs(post)} paragraphs · {len(post.split())} words")
        st.code(post, language=None, wrap_lines=True)
        st.download_button(
            "Download post as TXT",
            post.encode("utf-8"),
            file_name="linkedin-post.txt",
            mime="text/plain; charset=utf-8",
            on_click="ignore",
        )


def main() -> None:
    """Render the input form, routing information, and approved output."""
    st.set_page_config(page_title=TITLE, layout="centered")
    st.title(TITLE)
    st.caption("Choose a topic and language, then see which writer handles your post.")

    with st.container(border=True):
        st.subheader("Draft settings")
        st.button(
            "AI in Healthcare — English",
            on_click=load_example,
            args=("AI in Healthcare", "English"),
        )
        st.button(
            "Remote Work Productivity — Bengali",
            on_click=load_example,
            args=("Remote Work Productivity", "Bengali"),
        )
        topic = st.text_input(
            "Topic", key="topic", placeholder="e.g. Leadership Skills"
        )
        language = st.selectbox("Language", LANGUAGES, key="language")
        if language == "Custom":
            language = st.text_input("Custom language", placeholder="e.g. Japanese")
        if st.button("Generate LinkedIn Post", type="primary"):
            generate(topic, language)

    if "result" in st.session_state:
        result = st.session_state.result
        if st.button("Regenerate"):
            generate(result["topic"], result["language"])
        show_result(st.session_state.result)
    else:
        st.subheader("Workflow")
        show_path()


if __name__ == "__main__":
    main()
