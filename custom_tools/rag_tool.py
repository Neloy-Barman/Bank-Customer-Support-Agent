"""
python -m custom_tools.rag_tool
"""

from openai import OpenAI
from qdrant_client import QdrantClient
from crewai.tools import tool


from config.embedding_conf import (
    EMBEDDING_API_KEY,
    EMBEDDING_BASE_URL,
    EMBEDDING_MODEL,
)
from config.qdrant_conf import QDRANT_COLLECTION, QDRANT_HOST, QDRANT_PORT

TOP_K = 3


@tool()
def retrieval_augmented_generation(query: str) -> list[dict]:
    """Search the bank's FAQ knowledge base for general banking information.

    Use this tool for FAQ-type questions about bank services, policies, fees,
    branch information, account procedures, card procedures, and similar general
    information. Do not use it for customer-specific account balances, card
    status, or card-blocking actions.

    Args:
        query: The customer's FAQ question or a concise search query.

    Returns:
        A list of matching FAQ entries. Each entry contains an answer and faq_id.
    """
    # 1. Convert the customer's query into an embedding vector.
    openai_client = OpenAI(
        api_key=EMBEDDING_API_KEY,
        base_url=EMBEDDING_BASE_URL,
    )

    response = openai_client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=[query],
    )

    query_vector = response.data[0].embedding

    # 2. Search Qdrant for the most relevant FAQ entries.
    qdrant_client = QdrantClient(
        host=QDRANT_HOST,
        port=QDRANT_PORT,
    )

    results = qdrant_client.query_points(
        collection_name=QDRANT_COLLECTION,
        query=query_vector,
        limit=TOP_K,
        with_payload=True,
    )

    # 3. Return structured results that the agent can use in its final answer.
    return [
        {
            "answer": point.payload["answer"],
            "faq_id": point.payload["faq_id"],
        }
        for point in results.points
    ]


if __name__ == "__main__":
    query = "What documents are required to open a savings account?"
    print(f"Query: {query}\n")

    results = retrieval_augmented_generation.run(query)

    print(f"Top {TOP_K} Results:\n")
    for result in results:
        print(f"FAQ ID: {result['faq_id']}")
        print(f"Answer: {result['answer']}\n---")
