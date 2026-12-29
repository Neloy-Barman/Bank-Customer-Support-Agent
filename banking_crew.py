from crewai import Agent, Task, Crew, Process

from llm import get_llm
from config.support_agent_conf import (
    SUPPORT_AGENT_ROLE,
    SUPPORT_AGENT_GOAL,
    SUPPORT_AGENT_BACKSTORY,
    SUPPORT_AGENT_TASK_DESCRIPTION_TEMPLATE,
    SUPPORT_AGENT_TASK_EXPECTED_OUTPUT,
)


class BankSupportAgentCrew:
    """Bank Customer Support Agent Crew with configurable settings from config files."""

    def __init__(self):
        self.llm = get_llm()

        # Build agent from config (no tools during init to avoid BaseTool issues)
        self.support_agent = Agent(
            role=SUPPORT_AGENT_ROLE,
            goal=SUPPORT_AGENT_GOAL,
            backstory=SUPPORT_AGENT_BACKSTORY,
            llm=self.llm,
            verbose=True,
        )

        # Build task from config
        description = SUPPORT_AGENT_TASK_DESCRIPTION_TEMPLATE.replace("{query}", "{query}")
        self.support_task = Task(
            description=description,
            expected_output=SUPPORT_AGENT_TASK_EXPECTED_OUTPUT,
            agent=self.support_agent,
            verbose=True,
        )

        self.crew = Crew(
            agents=[self.support_agent],
            tasks=[self.support_task],
            process=Process.sequential,
            verbose=True,
        )

    def kickoff(self, inputs: dict[str, str]) -> object:
        """Kickoff the crew with given inputs.

        Args:
            inputs: Dictionary of input variables for the task (e.g., {"query": "..."})

        Returns:
            CrewResult with the final output from the task.
        """
        return self.crew.kickoff(inputs=inputs)

    @property
    def agent(self):
        """Get the support agent."""
        return self.support_agent

    @property
    def task(self):
        """Get the support task."""
        return self.support_task


# Singleton instance for convenient import
crew_instance = BankSupportAgentCrew()
