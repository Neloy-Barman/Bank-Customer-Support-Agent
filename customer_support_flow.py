from crewai.flow import router
from crewai.flow.flow import Flow, start, listen, or_
from schemas import ConversationState
from llm.intent_classification import classify_intent
from custom_tools.prompt_guard_tool import scan_prompt
from custom_tools.rag_tool import retrieval_augmented_generation
from crews.banking_crew import BankSupportAgentCrew
from crewai.flow.persistence import persist


@persist()
class CustomerSupportFlow(Flow[ConversationState]):
    @start()
    def receive_input(self):
        # Fetch the user input for the current query
        # self.state.user_input = input("User Message: ")
        # self.stage = "ACC_QUERY"
        # Classify User Query
        # ...................
        # classification_intent = "RAG"
        # classification_intent = "OUT_OF_SCOPE"
        # classification_intent = "ACC_QUERY"

        # return classification_intent
        # self.state.stage = "AWATING_OTP"
        # pass
        # classification_intent = "RAG"

        self.state.conversation_buffer.append(
            {
                "role": "user",
                "content": self.state.user_input,
            },
        )

        blocked = scan_prompt(self.state.user_input)

        if blocked:
            classification_intent = "PROMPT_INJECTION"
            self.state.stage = None
        else:
            classification = classify_intent(
                user_query=self.state.user_input,
            )
            self.state.language = classification.language.value
            classification_intent = classification.intent.value

        return classification_intent

        # if self.state == "AWATING_OTP":

    @router(receive_input)
    def route(self, classification_intent):
        if self.state.stage == "AWATING_OTP":
            return "CHECK_OTP"
        return classification_intent

    @listen("PROMPT_INJECTION")
    def prompt_injection(self):
        return "Sorry, I cannot answer to that."

    @listen("RAG")
    def handle_rag(self):
        results = retrieval_augmented_generation(self.state.user_input)

        if not results:
            return "Sorry, I could not find an answer to that question."

        top_result = results[0]
        return f"{top_result['answer']}, citation: {top_result['faq_id']}"

    @router("ACC_QUERY")
    def acc_query(self):
        self.state.pending_query = self.state.user_input
        if self.state.verified:
            return "AGENT_KICKOFF"
        if self.state.verification_retry_count <= 0:
            return "HUMAN_HANDOFF"
        return "ASK_OTP"

    @listen("ASK_OTP")
    def ask_otp(self):
        self.state.stage = "AWATING_OTP"
        return "Please enter your OTP."

    @router("CHECK_OTP")
    def check_otp(self):
        if self.state.user_input.strip() == "482916":
            self.state.verified = True
            self.state.stage = None
            return "AGENT_KICKOFF"

        self.state.verification_retry_count -= 1
        if self.state.verification_retry_count <= 0:
            self.state.stage = None
            return "HUMAN_HANDOFF"
        return "RETRY_OTP"

    @listen("RETRY_OTP")
    def retry_otp(self):
        return f"Wrong OTP. {self.state.verification_retry_count} attempt(s) left."

    @listen("AGENT_KICKOFF")
    def agent_kickoff(self):
        query = self.state.pending_query or self.state.user_input
        crew = BankSupportAgentCrew()
        result = crew.kickoff(inputs={"query": query})
        return str(result)

    @listen("HUMAN_HANDOFF")
    def human_handoff(self):
        # Human Handoff code snippets
        # ...........................
        result = "HUMAN HANDOFF RESULT!!!!!!!!!"
        print(result)
        return result

    @listen("OUT_OF_SCOPE")
    def out_of_scope(self):
        # Out of Scope code snippets
        # ...........................
        result = "OUT-OF-SCOPE RESULT!!!!!!!!!"
        print(result)
        return result

    @listen(
        or_(
            agent_kickoff,
            handle_rag,
            out_of_scope,
            human_handoff,
            prompt_injection,
        )
    )
    def merge_conversation_buffer(self, result):
        self.state.conversation_buffer.append(
            {
                "role": "assistant",
                "content": result,
            },
        )
        return result
