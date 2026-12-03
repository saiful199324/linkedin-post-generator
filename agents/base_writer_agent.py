"""Shared LangChain agent behavior for the two writing specialists."""

from abc import ABC, abstractmethod

from langchain.agents import create_agent
from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate

from schemas.models import PostRequest

WRITER_REQUEST_PROMPT = ChatPromptTemplate.from_messages(
    [("human", "Topic: {topic}\nLanguage: {language}\nReview feedback: {feedback}")]
)


class BaseWriterAgent(ABC):
    """Define a common writing interface and keep model invocation in one place."""

    def __init__(self, model: BaseChatModel) -> None:
        # Writing needs only the model and the specialization prompt.
        self._agent = create_agent(
            model=model, tools=[], system_prompt=self.system_prompt
        )

    @property
    @abstractmethod
    def system_prompt(self) -> str:
        """The system instructions supplied by the writing specialist."""

    def write(self, request: PostRequest, feedback: str = "") -> str:
        """Start a fresh LangChain agent invocation for each draft."""
        messages = WRITER_REQUEST_PROMPT.format_messages(
            topic=request.topic,
            language=request.language,
            feedback=feedback or "No prior feedback. Write an initial draft.",
        )
        result = self._agent.invoke({"messages": messages})
        return result["messages"][-1].text.strip()
