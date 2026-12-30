import asyncio
from pathlib import Path
from fastapi.responses import FileResponse
from crews.banking_crew import BankSupportAgentCrew
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from custom_tools.human_input_bridge import human_input_handler
from schemas.conversation_state import ConversationState, session_state

app = FastAPI()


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

    html_file = Path(__file__).resolve().parent / "static" / "index.html"
    return FileResponse(html_file)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.websocket("/ws")
async def chat_socket(websocket: WebSocket) -> None:
    await websocket.accept()

    # Each WebSocket connection represents one chat session.
    # Closing and reconnecting starts a fresh session and conversation history.
    state = ConversationState()
    state_token = session_state.set(state)

    # Capture this connection's event loop before entering the worker thread.
    loop = asyncio.get_running_loop()

    def browser_input(prompt: str, default_message: str) -> str:
        """
        Called by verification/approval hooks inside the crew's worker thread.

        It sends a question to the browser, waits for the browser's response,
        and returns that response to the paused hook.
        """

        async def ask_browser() -> str:
            await websocket.send_json(
                {
                    "type": "input_required",
                    "prompt": prompt,
                    "message": default_message,
                }
            )

            # Keep reading until the browser sends an input response.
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

        # Schedule the async browser exchange on FastAPI's event loop.
        # The worker thread waits here without blocking that event loop.
        future = asyncio.run_coroutine_threadsafe(
            ask_browser(),
            loop,
        )

        return future.result()

    # Your human_input_bridge will now use browser_input for this connection.
    handler_token = human_input_handler.set(browser_input)

    try:
        while True:
            # Normal customer messages use:
            # {"type": "message", "content": "..."}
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

            try:
                # CrewAI is synchronous. Running it with to_thread prevents
                # LLM/database work from blocking FastAPI's event loop.
                result = await asyncio.to_thread(
                    run_crew,
                    user_input,
                )

            except WebSocketDisconnect:
                raise

            except Exception as exc:
                # Development error response. Avoid exposing internal exception
                # details to users when deploying this publicly.
                print(f"Agent error: {exc}")

                await websocket.send_json(
                    {
                        "type": "error",
                        "content": f"Agent error: {exc}",
                    }
                )
                continue

            reply = str(result)

            # Save history only after a successful crew execution, matching
            # the behavior of your existing CLI.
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
        # The browser closed the chat connection.
        print("Chat client disconnected.")

    finally:
        # Clean up this connection's ContextVar values.
        human_input_handler.reset(handler_token)
        session_state.reset(state_token)
