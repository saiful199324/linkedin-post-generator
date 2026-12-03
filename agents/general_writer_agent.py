"""General-topic LinkedIn writer."""

from agents.base_writer_agent import BaseWriterAgent
from prompts.general_writer_prompt import GENERAL_WRITER_PROMPT


class GeneralWriterAgent(BaseWriterAgent):
    """Use a prompt for relatable workplace and general topics."""

    @property
    def system_prompt(self) -> str:
        return GENERAL_WRITER_PROMPT
