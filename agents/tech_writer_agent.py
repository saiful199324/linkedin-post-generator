"""Technology-focused LinkedIn writer."""

from agents.base_writer_agent import BaseWriterAgent
from prompts.tech_writer_prompt import TECH_WRITER_PROMPT


class TechWriterAgent(BaseWriterAgent):
    """Use a prompt for accessible, practical technology writing."""

    @property
    def system_prompt(self) -> str:
        return TECH_WRITER_PROMPT
