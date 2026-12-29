from crewai.flow import router
from crewai.flow.flow import Flow, start, listen
from schemas import ConversationState


class CustomerSupportFlow(Flow[ConversationState]):
    @start()
    def user_input(self):
        # Fetch the user input for the current query
        self.state.user_input = input("User Message: ")
        # self.stage = "ACC_QUERY"
        # Classify User Query
        # ...................
        # classification_intent = "RAG"
        # classification_intent = "OUT_OF_SCOPE"
        classification_intent = "ACC_QUERY"

        return classification_intent

    @router(user_input)
    def route(self, classification_intent):
        return classification_intent

    @listen("RAG")
    def retrieval_augmented_generation(self):
        # RAG Relatable code snippets
        # ...........................
        result = "RAG RESULT!!!!!!!!!"
        print(result)
        return result

    @router("ACC_QUERY")
    def acc_query(self):
        # ACC QUERY code snippets
        # ...........................
        if self.state.verification_retry_count == 0:
            return "HUMAN_HANDOFF"
        if not self.state.verified:
            self.state.verification_retry_count -= 1
            otp_input = input("Please enter your OTP: ")
            if str(otp_input) == "482916":
                return "AGENT_KICKOFF"
            else:
                return "HUMAN_HANDOFF"
        return "AGENT_KICKOFF"

    @listen("AGENT_KICKOFF")
    def agent_kickoff(self):
        # AGENT KICKOFF code snippets
        # ...........................
        result = "AGENT KICKOFF RESULT!!!!!!!!!"
        print(result)
        return result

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
