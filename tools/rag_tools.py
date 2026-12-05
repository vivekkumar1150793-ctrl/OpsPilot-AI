
import os
import json
import hashlib
import numpy as np

from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI


BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")

KB_DIR = BASE_DIR / "knowledge_base"
INDEX_DIR = BASE_DIR / "data" / "rag_index"

EMBEDDING_MODEL = os.getenv(
    "OPENAI_EMBEDDING_MODEL",
    "text-embedding-3-small"
)


def get_client():

    return OpenAI(
        timeout=60.0,
        max_retries=1
    )


def load_documents():

    documents = []

    for path in sorted(KB_DIR.rglob("*.md")):

        content = path.read_text(
            encoding="utf-8"
        ).strip()

        if not content:
            continue

        # Our documents are short, so each document
        # is treated as one retrieval chunk.

        documents.append({
            "document_id": path.stem,
            "source": path.relative_to(
                KB_DIR
            ).as_posix(),
            "category": path.parent.name,
            "content": content
        })

    return documents


def get_document_hash(documents):

    serialized = json.dumps(
        documents,
        sort_keys=True
    )

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()


def create_embeddings(texts):

    response = get_client().embeddings.create(
        model=EMBEDDING_MODEL,
        input=texts
    )

    ordered = sorted(
        response.data,
        key=lambda item: item.index
    )

    vectors = np.array(
        [item.embedding for item in ordered],
        dtype=np.float32
    )

    norms = np.linalg.norm(
        vectors,
        axis=1,
        keepdims=True
    )

    return vectors / np.maximum(norms, 1e-12)


def build_index():

    documents = load_documents()

    if not documents:
        raise ValueError(
            "No knowledge documents found."
        )

    INDEX_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print(
        f"Embedding {len(documents)} documents..."
    )

    vectors = create_embeddings([
        document["content"]
        for document in documents
    ])

    np.save(
        INDEX_DIR / "vectors.npy",
        vectors
    )

    metadata = {
        "model": EMBEDDING_MODEL,
        "document_hash": get_document_hash(
            documents
        ),
        "documents": documents
    }

    (INDEX_DIR / "metadata.json").write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8"
    )

    print(
        f"Vector index created: "
        f"{len(documents)} documents"
    )

    print(
        f"Embedding dimensions: "
        f"{vectors.shape[1]}"
    )


def search_knowledge_base(query, top_k=3):

    if not isinstance(query, str):
        raise ValueError("Query must be text.")

    query = query.strip()

    if not query:
        raise ValueError("Query cannot be empty.")

    top_k = max(1, min(int(top_k), 3))

    metadata_file = INDEX_DIR / "metadata.json"
    vector_file = INDEX_DIR / "vectors.npy"

    if not metadata_file.exists() or not vector_file.exists():

        raise RuntimeError(
            "Knowledge index not found. "
            "Run build_index first."
        )

    metadata = json.loads(
        metadata_file.read_text(
            encoding="utf-8"
        )
    )

    documents = metadata["documents"]

    if metadata["model"] != EMBEDDING_MODEL:

        raise RuntimeError(
            "Embedding model changed. Rebuild index."
        )

    if (
        get_document_hash(load_documents())
        != metadata["document_hash"]
    ):

        raise RuntimeError(
            "Knowledge documents changed. "
            "Rebuild index."
        )

    vectors = np.load(
        vector_file,
        allow_pickle=False
    )

    query_vector = create_embeddings(
        [query[:2000]]
    )[0]

    if vectors.shape != (
        len(documents),
        len(query_vector)
    ):
        raise RuntimeError(
            "Invalid vector index dimensions."
        )

    # Both document and query vectors are normalized.
    # Dot product therefore gives cosine similarity.

    similarities = vectors @ query_vector

    ranked = np.argsort(
        similarities
    )[::-1][:top_k]

    results = []

    for index in ranked:

        index = int(index)

        document = documents[index]

        results.append({
            "document_id": document["document_id"],
            "source": document["source"],
            "category": document["category"],
            "similarity_score": round(
                float(similarities[index]), 4
            ),
            "content": document["content"]
        })

    return {
        "query": query,
        "embedding_model": EMBEDDING_MODEL,
        "retrieved_documents": len(results),
        "results": results
    }
