"""
python -m crews.banking_crew
"""

from crewai import Agent, Crew, Process, Task

from config.support_agent_conf import (
    SUPPORT_AGENT_BACKSTORY,
    SUPPORT_AGENT_GOAL,
    SUPPORT_AGENT_ROLE,
    SUPPORT_AGENT_TASK_DESCRIPTION_TEMPLATE,
    SUPPORT_AGENT_TASK_EXPECTED_OUTPUT,
)
from custom_tools.account_relatables import (
    block_card,
    get_account_balance,
    get_card_status,
)
from custom_tools.handoff_tool import human_handoff
from custom_tools.rag_tool import retrieval_augmented_generation

from llm.llm_factory import LLMFactory
from schemas.conversation_state import session_state


class BankSupportAgentCrew:
    """Bank Customer Support Agent Crew with configurable settings from config files."""

    def __init__(self):
        self.factory = LLMFactory()
        self.tools = [
            get_account_balance,
            get_card_status,
            block_card,
            retrieval_augmented_generation,
            human_handoff,
        ]
        self._task_description = SUPPORT_AGENT_TASK_DESCRIPTION_TEMPLATE.replace(
            "{query}", "{query}"
        )
        self.crew = self._build_crew_stack(self.factory.primary_llm)

    @staticmethod
    def _format_conversation_history() -> str:
        """Return the existing conversation buffer without changing its entries."""

        history = session_state.get().conversation_buffer

        return str(history) if history else "No previous conversation."

    def _build_crew_stack(self, llm) -> Crew:
        agent = Agent(
            role=SUPPORT_AGENT_ROLE,
            goal=SUPPORT_AGENT_GOAL,
            backstory=SUPPORT_AGENT_BACKSTORY,
            llm=llm,
            tools=self.tools,
            verbose=True,
        )
        task = Task(
            description=self._task_description,
            expected_output=SUPPORT_AGENT_TASK_EXPECTED_OUTPUT,
            agent=agent,
            verbose=True,
        )
        return Crew(
            agents=[agent],
            tasks=[task],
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
        crew_inputs = {
            "query": inputs["query"],
            "history": self._format_conversation_history(),
        }
        try:
            return self.crew.kickoff(
                inputs=crew_inputs,
            )
        except Exception as e:
            print(f"Error: {e}")
            print("Build the CrewAI stack with the fallback LLM...")
            self.crew = self._build_crew_stack(self.factory.fallback_llm)
            return self.crew.kickoff(
                inputs=crew_inputs,
            )


# Singleton instance for convenient import
crew_instance = BankSupportAgentCrew()


if __name__ == "__main__":
    query = "What is my account balance?"
    result = crew_instance.kickoff(
        inputs={"query": query},
    )
    print(f"\nRESULT: {result}")
