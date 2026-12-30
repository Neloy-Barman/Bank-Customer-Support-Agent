# from uuid import uuid4

# from customer_support_flow import CustomerSupportFlow

# if __name__ == "__main__":
#     session_id = str(uuid4())  # one per chat session
#     flow = CustomerSupportFlow()
#     # flow.plot()

#     while True:
#         message = input("User: ")
#         if message.lower() == "exit":
#             break

#         reply = flow.kickoff(
#             inputs={
#                 # "id": session_id,
#                 "user_input": message,
#                 # "stage": "AWAITING_OTP",
#             },
#             # restore_from
#         )
#         print("AI Agent:", reply)
#         print(f"Flow State: {flow.state}")


from crews.banking_crew import BankSupportAgentCrew
from schemas.conversation_state import ConversationState, session_state


def main() -> None:
    state = ConversationState()
    token = session_state.set(state)

    try:
        while True:
            user_input = input("You: ").strip()
            if not user_input:
                continue
            if user_input.lower() in {"exit", "quit"}:
                break

            result = BankSupportAgentCrew().kickoff(
                inputs={
                    "query": user_input,
                }
            )

            reply = str(result)
            state.conversation_buffer.extend(
                [
                    {
                        "role": "user",
                        "content": user_input,
                    },
                    {
                        "role": "assistant",
                        "content": reply,
                    },
                ]
            )
            print(f"Agent: {reply}")
    finally:
        session_state.reset(token)


if __name__ == "__main__":
    main()
