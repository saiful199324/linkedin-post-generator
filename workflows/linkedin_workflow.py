"""Route each request to one writer and validate the resulting LinkedIn post."""

from typing import Any, Literal

from langgraph.graph import END, START, StateGraph
from openai import APIError

from agents.general_writer_agent import GeneralWriterAgent
from agents.router_agent import RouterAgent
from agents.tech_writer_agent import TechWriterAgent
from config.settings import Settings
from schemas.models import Category, PostRequest
from services.llm_service import LLMService, ModelResponseError, model_error_message
from services.output_validator import OutputValidator
from workflows.state import WorkflowState

WRITER_NAMES = {"Tech": "Tech Writer Agent", "General": "General Writer Agent"}


class LinkedInWorkflow:
    """Compose injectable components and compile the LangGraph workflow."""

    def __init__(
        self,
        router: RouterAgent,
        tech_writer: TechWriterAgent,
        general_writer: GeneralWriterAgent,
        validator: OutputValidator,
        max_retries: int = 2,
    ) -> None:
        if not 0 <= max_retries <= 2:
            raise ValueError("max_retries must be between 0 and 2.")
        self._router = router
        self._writers = {"Tech": tech_writer, "General": general_writer}
        self._validator = validator
        self._max_retries = max_retries

        graph = StateGraph(WorkflowState)
        graph.add_node("router", self._classify)
        graph.add_node("tech_writer", self._write)
        graph.add_node("general_writer", self._write)
        graph.add_node("validator", self._validate)
        graph.add_edge(START, "router")
        # Both conditional edges share the same category-to-writer mapping.
        writer_nodes = {"Tech": "tech_writer", "General": "general_writer"}
        graph.add_conditional_edges("router", self._category, writer_nodes)
        graph.add_edge("tech_writer", "validator")
        graph.add_edge("general_writer", "validator")
        graph.add_conditional_edges(
            "validator", self._after_validation, {**writer_nodes, "finish": END}
        )
        self._graph = graph.compile()

    @staticmethod
    def _category(state: WorkflowState) -> Category:
        return state["category"]

    def _classify(self, state: WorkflowState) -> dict[str, Any]:
        classification = self._router.classify(state["topic"])
        return {
            "category": classification.category,
            "classification_reason": classification.reason,
            "selected_agent": WRITER_NAMES[classification.category],
        }

    def _write(self, state: WorkflowState) -> dict[str, Any]:
        writer = self._writers[state["category"]]
        feedback = state.get("validation_feedback", "")
        request = PostRequest(topic=state["topic"], language=state["language"])
        post = writer.write(request, feedback)
        return {
            "generated_post": post,
            "retry_count": state["retry_count"] + int("generated_post" in state),
            "validation_passed": None,
            "validation_feedback": "",
        }

    def _validate(self, state: WorkflowState) -> dict[str, Any]:
        request = PostRequest(topic=state["topic"], language=state["language"])
        passed, feedback = self._validator.validate(request, state["generated_post"])
        update = {"validation_passed": passed, "validation_feedback": feedback}
        if not passed and state["retry_count"] >= self._max_retries:
            update["error"] = "The post did not pass validation within the draft limit."
        return update

    def _after_validation(self, state: WorkflowState) -> Category | Literal["finish"]:
        # A failed draft returns to the same writer until its retry budget is used.
        if state["validation_passed"] or state["retry_count"] >= self._max_retries:
            return "finish"
        return state["category"]

    def run(self, request: PostRequest) -> WorkflowState:
        """Keep completed routing details if an API call fails mid-run."""
        state: WorkflowState = {
            "topic": request.topic,
            "language": request.language,
            "retry_count": 0,
        }
        try:
            for snapshot in self._graph.stream(state, stream_mode="values"):
                state = snapshot
        except (APIError, ModelResponseError) as error:
            state["error"] = model_error_message(error)
        return state


def build_workflow(settings: Settings) -> LinkedInWorkflow:
    """Connect the real OpenAI components for both application interfaces."""
    service = LLMService(settings)
    router_model = service.create_model(settings.router_temperature)
    writer_model = service.create_model(settings.writer_temperature)
    return LinkedInWorkflow(
        router=RouterAgent(router_model),
        tech_writer=TechWriterAgent(writer_model),
        general_writer=GeneralWriterAgent(writer_model),
        validator=OutputValidator(service.create_model(0)),
        max_retries=settings.max_retries,
    )
