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
from custom_tools.prompt_guard_tool import scan_prompt
from schemas.conversation_state import ConversationState, session_state

# # =================== WORKING ======================
# from phoenix.otel import register
# from config.phoenix_config import (
#     PHOENIX_AUTO_INSTRUMENT,
#     PHOENIX_PROJECT_NAME,
#     PHOENIX_COLLECTOR_ENDPOINT,
# )
# tracer_provider = register(
#     project_name=PHOENIX_PROJECT_NAME,
#     auto_instrument=PHOENIX_AUTO_INSTRUMENT,
# )
# # =================== WORKING ======================

# import os
# from opentelemetry import trace
# from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
# from opentelemetry.sdk.resources import Resource
# from opentelemetry.sdk.trace import TracerProvider
# from openinference.instrumentation.crewai import CrewAIInstrumentor
# from openinference.instrumentation.openai import OpenAIInstrumentor

# from observability.pii_redacting_span_processor import PIIRedactingSpanProcessor

# # 1. Set your Project Name (Phoenix will automatically create this tab)
# PROJECT_NAME = "banking_customer_support_agent"

# resource = Resource.create(
#     attributes={
#         "openinference.project.name": PROJECT_NAME,
#         "project_name": PROJECT_NAME,
#         "service.name": PROJECT_NAME,
#     }
# )

# # 2. Setup Provider with Redaction Processor
# tracer_provider = TracerProvider(resource=resource)

# phoenix_exporter = OTLPSpanExporter(
#     endpoint="http://localhost:6006/v1/traces",
#     headers={"x-phoenix-project-name": PROJECT_NAME},  # Backup routing header
# )

# pii_processor = PIIRedactingSpanProcessor(exporter=phoenix_exporter)
# tracer_provider.add_span_processor(pii_processor)
# trace.set_tracer_provider(tracer_provider)

# # 3. Instrument CrewAI & OpenAI
# CrewAIInstrumentor().instrument(tracer_provider=tracer_provider)
# OpenAIInstrumentor().instrument(tracer_provider=tracer_provider)


from observability.phoenix_tracer import setup_tracing

setup_tracing()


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
            try:
                blocked = scan_prompt(prompt=user_input)
            except Exception as exc:
                # Log only the error type—not the customer's prompt.
                print(f"PromptGuard error: {type(exc).__name__}")
                print(
                    "Agent: I cannot process your message right now. Please try again."
                )
                continue
            if blocked:
                reply = "Sorry, I can't reply to that."
                state.prompt_injection_attempt_buffer.append(
                    user_input,
                )
            else:
                result = BankSupportAgentCrew().kickoff(
                    inputs={
                        "query": user_input,
                    }
                )

                reply = str(result)
                state.conversation_buffer.extend(
                    [
                        {"role": "user", "content": user_input},
                        {"role": "assistant", "content": reply},
                    ]
                )
            print(f"Agent: {reply}")
    finally:
        session_state.reset(token)


if __name__ == "__main__":
    main()
