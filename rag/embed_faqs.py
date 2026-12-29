import csv
import sys
import uuid
from pathlib import Path

from openai import OpenAI
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from config.embedding_conf import (
    EMBEDDING_API_KEY,
    EMBEDDING_BASE_URL,
    EMBEDDING_MODEL,
)
from config.qdrant_conf import QDRANT_COLLECTION, QDRANT_HOST, QDRANT_PORT

CSV_PATH = PROJECT_ROOT / "raw_data" / "bank_faqs.csv"
BATCH_SIZE = 16


def load_faqs() -> list[dict]:
    with CSV_PATH.open(newline="", encoding="utf-8") as file:
        return [
            {
                "faq_id": row["ID"].strip(),
                "question": row["Question"].strip(),
                "answer": row["Answer"].strip(),
            }
            for row in csv.DictReader(file)
        ]


def main() -> None:
    faqs = load_faqs()
    texts = [
        f"Question: {faq['question']}\nAnswer: {faq['answer']}"
        for faq in faqs
    ]

    openai_client = OpenAI(
        api_key=EMBEDDING_API_KEY,
        base_url=EMBEDDING_BASE_URL,
    )
    vectors: list[list[float]] = []

    for start in range(0, len(texts), BATCH_SIZE):
        batch = texts[start : start + BATCH_SIZE]
        response = openai_client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=batch,
        )
        batch_vectors = [item.embedding for item in response.data]

        if len(batch_vectors) != len(batch):
            raise RuntimeError("Embedding count mismatch")

        vectors.extend(batch_vectors)

    vector_size = len(vectors[0])
    qdrant_client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

    if not qdrant_client.collection_exists(QDRANT_COLLECTION):
        qdrant_client.create_collection(
            collection_name=QDRANT_COLLECTION,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE,
            ),
        )
    else:
        existing_size = qdrant_client.get_collection(
            QDRANT_COLLECTION
        ).config.params.vectors.size

        if existing_size != vector_size:
            raise RuntimeError(
                f"Collection vector size {existing_size} does not match {vector_size}"
            )

    points = [
        PointStruct(
            id=str(uuid.uuid5(uuid.NAMESPACE_URL, f"bank_faqs:{faq['faq_id']}")),
            vector=vector,
            payload={
                "faq_id": faq["faq_id"],
                "question": faq["question"],
                "answer": faq["answer"],
            },
        )
        for faq, vector in zip(faqs, vectors)
    ]

    qdrant_client.upsert(
        collection_name=QDRANT_COLLECTION,
        points=points,
        wait=True,
    )

    print(
        f"Embedded and upserted {len(points)} FAQs into '{QDRANT_COLLECTION}'"
    )


if __name__ == "__main__":
    main()
