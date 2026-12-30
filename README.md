# Bank-Customer-Support-Agent

A multilingual AI banking support agent that answers general banking FAQs and helps customers check account balances, view card status, and block cards. It uses OTP verification and human approval to protect sensitive operations, with human handoff when additional assistance is required. The agent supports English, Bangla, and Banglish through both CLI and browser-based chat interfaces.

## Tech Stack

- **Language:** Python
- **Agent Framework:** CrewAI
- **LLM Models:**
  - **LM Studio (local):** `qwen3.5-9b`
  - **Gemini (fallback):** `gemini-2.5-flash-lite`
- **Embedding Model:** `text-embedding-mxbai-embed-large-v1`
- **Vector Database:** Qdrant
- **Customer Database:** PostgreSQL
- **Observability:** Arize Phoenix
- **Backend:** FastAPI

## Application Workflow

```
                         CUSTOMER MESSAGE
                      Browser Chat or Terminal
                               |
                               v
                    PROMPTGUARD SAFETY CHECK
               Blocks unsafe or manipulative messages
                       /               \
                  Blocked               Safe
                     |                   |
                     v                   v
                 FIXED REFUSAL       AI SUPPORT AGENT
          No agent or tool call   Reasons using the message,
                                  history, and instructions
                                           |
             +-----------------+-----------+------------+----------------+
             |                 |                        |                |
             v                 v                        v                v
      GENERAL BANKING     BALANCE OR CARD          BLOCK CARD       HUMAN SUPPORT
          QUESTION           STATUS                                     |
             |                 |                        |               |
             v                 v                        v               |
        FAQ RETRIEVAL      OTP VERIFICATION        OTP VERIFICATION     |
          Qdrant            Security Step           Security Step       |
             |                 |                        |               |
             |                 v                        v               |
             |          READ CUSTOMER DATA        HUMAN APPROVAL        |
             |            PostgreSQL             Proceed / Discard      |
             |                 |                        |               |
             |                 |                 +------+------+        |
             |                 |                 |             |        |
             |                 |              Proceed       Discard     |
             |                 |                 |             |        |
             |                 |            UPDATE CARD      CANCEL     |
             |                 |             PostgreSQL      SAFELY     |
             |                 |                 |             |        |
             +-----------------+-----------------+-------------+--------+
                               |
                               v
                 CUSTOMER RECEIVES RESPONSE
                Answer, confirmation, or cancellation
                               |
                               v
                    SAVE CONVERSATION HISTORY

             OTP VERIFICATION SECURITY STEP
             -------------------------------
             Already verified?
                 ├── Yes → Continue to the requested operation
                 └── No  → Ask for OTP
                              ├── Correct OTP → Verify and continue
                              ├── Incorrect OTP → Retry if attempts remain
                              ├── Customer enters E → Cancel verification
                              └── Attempts exhausted
                                    → Deny the banking operation
                                    → Human Handoff
                                    → Reason: "OTP Verification Failed"

                               HUMAN HANDOFF
                   Reason, session language, and conversation summary


                    ARIZE PHOENIX — SIDE PANEL
               Observability and tracing across the flow
          Monitors execution; does not make business decisions
```

## Installation & Setup

**Step 1: Create and activate a virtual environment**

```powershell
python -m venv venv
venv\Scripts\activate
```

**Step 2: Install Python dependencies**

```powershell
pip install -r requirements.txt
```

**Step 3: Configure environment variables**

```powershell
Copy-Item .env.example .env
```

Fill `.env` with your PostgreSQL, Qdrant, LLM, embedding, PromptGuard, and Phoenix settings.

**Step 4: Start Docker services**

```powershell
docker compose up -d
```

This starts PostgreSQL, Adminer, Qdrant, and Phoenix.

**Step 5: Load sample data**

```powershell
python -m db.load_customers
python -m rag.embed_faqs
```

This loads 3 customers and embeds 15 FAQs. The mock OTP is `482916`.

**Step 6: Run the application**

For CLI chat:

```powershell
python -m main
```

For browser chat:

```powershell
python -m uvicorn server:app --reload --port 8000
```

Open [http://localhost:8000](http://localhost:8000).

Optional dashboards:

- Adminer: [http://localhost:8080](http://localhost:8080)
- Qdrant: [http://localhost:6333/dashboard](http://localhost:6333/dashboard)
- Phoenix: [http://localhost:6006](http://localhost:6006)

<details>
<summary><b>What type of architecture does the AI application use: multi-agent or one agent with multiple tools?</b></summary>

The application uses **one agent with multiple tools**. The agent reasons about the customer’s query, selects and calls the appropriate tools, and generates the final response from their results.

</details>

<details>
<summary><b>How does the agent handle prompt-injection attempts?</b></summary>

Each customer message is scanned by **PromptGuard** before reaching the agent. Blocked messages are never sent to the LLM, no tools run, and the customer receives a fixed refusal reply. Only safe messages continue to the agent.

</details>

<details>
<summary><b>How is a customer verified before account-related operations?</b></summary>

Verification is controlled by application code, not the LLM. A session flag tracks whether the customer is verified. Before any balance, card-status, or card-blocking tool runs, a pre-tool-call hook checks this flag and requests OTP verification if needed. The protected tool can execute only when the hook allows it.

</details>

## Limitations

- The agent has not been extensively tested across edge cases, so its behavior may be unreliable in unusual or ambiguous scenarios.
- The quality and consistency of **Bangla and Banglish** responses may vary.
- The agent may generate responses that are broader or more verbose than necessary instead of addressing the customer’s query concisely.
- - Additional validation gates are needed to strengthen safety and better handle unexpected inputs, tool outputs, and edge cases.
- - The agent’s system and task prompts need further refinement to improve instruction following, response consistency, conciseness, and multilingual response quality.
