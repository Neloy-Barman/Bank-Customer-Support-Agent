import asyncio
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse

from crews.banking_crew import BankSupportAgentCrew
from custom_tools.prompt_guard_tool import scan_prompt
from custom_tools.human_input_bridge import human_input_handler
from observability.phoenix_tracer import setup_tracing
from schemas.conversation_state import ConversationState, session_state

# Initialize Phoenix once for this server process.
# Do not call setup_tracing() again for every message or WebSocket connection.
setup_tracing()


app = FastAPI()

BASE_DIR = Path(__file__).resolve().parent


def run_crew(user_input: str):
    """Run the synchronous crew inside a worker thread."""

    return BankSupportAgentCrew().kickoff(
        inputs={
            "query": user_input,
        }
    )


@app.get("/", include_in_schema=False)
def chat_page():
    """Serve the browser chat interface."""

    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.websocket("/ws")
async def chat_socket(websocket: WebSocket) -> None:
    await websocket.accept()

    # One conversation state per WebSocket connection.
    state = ConversationState()
    state_token = session_state.set(state)

    loop = asyncio.get_running_loop()

    def browser_input(prompt: str, default_message: str) -> str:
        """
        Send an OTP/approval request to the browser and wait for its response.

        This function runs inside the crew's worker thread. The async browser
        exchange is scheduled on FastAPI's event loop.
        """

        async def ask_browser() -> str:
            await websocket.send_json(
                {
                    "type": "input_required",
                    "prompt": prompt,
                    "message": default_message,
                }
            )

            while True:
                data = await websocket.receive_json()

                if data.get("type") == "input":
                    return str(data.get("content", ""))

                await websocket.send_json(
                    {
                        "type": "error",
                        "content": (
                            "The agent is waiting for your response "
                            "to the current prompt."
                        ),
                    }
                )

        future = asyncio.run_coroutine_threadsafe(
            ask_browser(),
            loop,
        )

        # Wait here without blocking FastAPI's event loop.
        return future.result()

    # Verification and approval hooks will now request input from this browser.
    handler_token = human_input_handler.set(browser_input)

    try:
        while True:
            data = await websocket.receive_json()

            if data.get("type") != "message":
                await websocket.send_json(
                    {
                        "type": "error",
                        "content": "Expected a customer message.",
                    }
                )
                continue

            user_input = str(data.get("content", "")).strip()

            if not user_input:
                continue

            # ---------------------------------------------------------
            # 1. Scan the normal customer message before it reaches the agent.
            # OTP/proceed/discard responses do not pass through this code.
            # ---------------------------------------------------------
            try:
                blocked = await asyncio.to_thread(
                    scan_prompt,
                    prompt=user_input,
                )

            except Exception as exc:
                # Fail closed: an unscanned message must not reach the agent.
                # Log only the exception type, not the customer's message.
                print(f"PromptGuard error: {type(exc).__name__}")

                await websocket.send_json(
                    {
                        "type": "agent_message",
                        "content": (
                            "I cannot process your message right now. "
                            "Please try again."
                        ),
                    }
                )
                continue

            if blocked:
                # Match your current main.py behavior.
                state.prompt_injection_attempt_buffer.append(user_input)

                # Do not run the crew and do not add this exchange to
                # conversation_buffer.
                await websocket.send_json(
                    {
                        "type": "agent_message",
                        "content": "Sorry, I can't reply to that.",
                    }
                )
                continue

            # ---------------------------------------------------------
            # 2. Only scanned and allowed messages reach the crew.
            # ---------------------------------------------------------
            try:
                result = await asyncio.to_thread(
                    run_crew,
                    user_input,
                )

            except WebSocketDisconnect:
                raise

            except Exception as exc:
                # Avoid exposing internal exception details to the browser.
                print(f"Agent error: {type(exc).__name__}")

                await websocket.send_json(
                    {
                        "type": "error",
                        "content": (
                            "The agent could not complete your request. "
                            "Please try again."
                        ),
                    }
                )
                continue

            reply = str(result)

            # ---------------------------------------------------------
            # 3. Save history only after a successful crew execution.
            # ---------------------------------------------------------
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

            await websocket.send_json(
                {
                    "type": "agent_message",
                    "content": reply,
                }
            )

    except WebSocketDisconnect:
        print("Chat client disconnected.")

    finally:
        # Clean up this connection's ContextVar values.
        human_input_handler.reset(handler_token)
        session_state.reset(state_token)
