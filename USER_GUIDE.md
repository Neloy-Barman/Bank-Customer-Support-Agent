# User Guide

## 1. Install Python dependencies

```powershell
pip install -r requirements.txt
```

If `venv` does not exist:

```powershell
python -m venv venv
```

## 2. Configure `.env`

```powershell
Copy-Item .env.example .env
```

Fill in `.env`:

- PostgreSQL: `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`
- Adminer: `ADMINER_PORT`
- Qdrant: `QDRANT_HOST`, `QDRANT_PORT`, `QDRANT_COLLECTION`
- OpenAI: `OPENAI_API_KEY`, `EMBEDDING_MODEL`, `LLM_MODEL`, `LLM_TEMPERATURE`
- `OPENAI_BASE_URL` is optional; it defaults to `https://api.openai.com/v1`

## 3. Start Docker services

```powershell
docker compose up -d
docker compose ps
```

Expected: `postgres`, `adminer`, and `qdrant` are running.

- Adminer: `http://localhost:8080`
  - System: PostgreSQL
  - Server: `postgres`
  - Username, password, database: values from `.env`
- Qdrant dashboard: `http://localhost:6333/dashboard`

## 4. Load customers into PostgreSQL

```powershell
python db/load_customers.py
```

Expected output:

```text
Loaded 3 customers
```

Check in Adminer with:

```sql
SELECT * FROM customers;
```

Expected: 3 rows.

Quick tool check:

```powershell
.\venv\Scripts\python.exe -c "from custom_tools import get_account_balance, get_card_status, verify_customer; print(get_account_balance('1234567890')); print(get_card_status('1234567890')); print(verify_customer('1234567890', '482916')); print(verify_customer('1234567890', '000000'))"
```

Expected:

```text
{'account_id': '1234567890', 'currency': 'BDT', 'available_balance': 45250.75, 'status': 'active'}
{'card_last4': '4521', 'status': 'active'}
{'verified': True}
{'verified': False}
```

The mock OTP is `482916`.

Optional card-block check:

```powershell
.\venv\Scripts\python.exe -c "from custom_tools import block_card; print(block_card('1234567890', 'Lost card'))"
```

Expected:

```text
{'success': True, 'reference': 'Card ending 4521 is blocked'}
```

This changes the card status to `blocked`.

## 5. Embed FAQs into Qdrant

```powershell
.\venv\Scripts\python.exe rag\embed_faqs.py
```

Expected output:

```text
Embedded and upserted 15 FAQs into 'bank_faqs'
```

Check the point count:

```powershell
.\venv\Scripts\python.exe -c "from qdrant_client import QdrantClient; print(QdrantClient(host='localhost', port=6333).count('bank_faqs', exact=True).count)"
```

Expected:

```text
15
```

You can also check `bank_faqs` in the Qdrant dashboard.

## 6. Check FAQ retrieval tool

```powershell
.\venv\Scripts\python.exe -c "from custom_tools import retrieval_augmented_generation; print(retrieval_augmented_generation('What documents do I need to open a savings account?'))"
```

Expected: a list of 3 dicts, ordered by similarity, with `answer` and `faq_id`:

```text
[{'answer': 'You need your National ID (NID), ...', 'faq_id': 'F01'}, {'answer': '...', 'faq_id': '...'}, {'answer': '...', 'faq_id': '...'}]
```

The first `faq_id` should be `F01`. If there are no matches, the result is `[]`.

## 7. Check handoff schema and tool

```powershell
.\venv\Scripts\python.exe -c "from schemas import HumanHandoffResponse; print(HumanHandoffResponse(reason='Customer requested a human agent', language='en', summary='Customer asked about a missing transfer.').model_dump())"
```

Expected:

```text
{'reason': 'Customer requested a human agent', 'language': 'en', 'summary': 'Customer asked about a missing transfer.'}
```

```powershell
.\venv\Scripts\python.exe -c "from custom_tools import human_handoff; print(human_handoff('Customer requested a human agent').model_dump())"
```

Expected:

```text
{'reason': 'Customer requested a human agent', 'language': 'en', 'summary': 'Dummy conversation summary.'}
```

## 8. Check LLM factory

```powershell
.\venv\Scripts\python.exe -c "from llm import get_llm; default_llm = get_llm(); custom_llm = get_llm(0.5); print(default_llm.model, default_llm.provider, default_llm.base_url, default_llm.temperature); print(custom_llm.temperature)"
```

Expected:

```text
<LLM_MODEL> openai <OPENAI_BASE_URL> <LLM_TEMPERATURE>
0.5
```

This only creates the CrewAI LLM objects and does not make an API call.

## 9. Check banking crew class

```powershell
.\venv\Scripts\python.exe -c "from banking_crew import crew_instance; print('BankSupportAgentCrew instance created successfully:', type(crew_instance).__name__); agent = crew_instance.agent; print('Agent role preview:', agent.role[:40])"
```

Expected:

```text
BankSupportAgentCrew instance created successfully: BankSupportAgentCrew
Bank Customer Support Agent...
```

The crew is defined in a class (`BankSupportAgentCrew`) following the `BrowserAutomationCrew` pattern. All agent role, goal, backstory and task description/configuration are loaded from config files. Use `crew_instance.kickoff(inputs={"query": "..."})` to run the crew.

## 10. Stop services

```powershell
docker compose down
```

Use `docker compose down -v` only if you also want to delete PostgreSQL and Qdrant data.

## Notes

- `db\load_customers.py` and `rag\embed_faqs.py` are safe to rerun.
- A Qdrant client/server version warning may appear; it does not stop the embedding script.
