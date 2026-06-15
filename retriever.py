"""Embedding, vector storage, and semantic retrieval."""

from __future__ import annotations

import json
from typing import Any

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

from config import CHROMA_DIR, CHUNKS_PATH, EMBEDDING_MODEL, TOP_K
from ingest import run_ingestion


class ReviewRetriever:
    def __init__(
        self,
        embedding_model: str = EMBEDDING_MODEL,
        top_k: int = TOP_K,
        chroma_dir: str | None = None,
    ) -> None:
        self.top_k = top_k
        self.embedding_model_name = embedding_model
        self.model = SentenceTransformer(embedding_model)
        self.client = chromadb.PersistentClient(
            path=str(chroma_dir or CHROMA_DIR),
            settings=Settings(anonymized_telemetry=False),
        )
        self.collection = self.client.get_or_create_collection(
            name="njit_math_reviews",
            metadata={"hnsw:space": "cosine"},
        )

    def embed_and_store(self, chunks: list[dict[str, Any]] | None = None) -> int:
        """Embed chunk records and persist them in ChromaDB."""
        if chunks is None:
            if CHUNKS_PATH.exists():
                chunks = json.loads(CHUNKS_PATH.read_text(encoding="utf-8"))
            else:
                chunks = run_ingestion()

        if self.collection.count() > 0:
            self.client.delete_collection("njit_math_reviews")
            self.collection = self.client.get_or_create_collection(
                name="njit_math_reviews",
                metadata={"hnsw:space": "cosine"},
            )

        texts = [chunk["text"] for chunk in chunks]
        ids = [chunk["id"] for chunk in chunks]
        metadatas = [
            {
                "source": chunk["source"],
                "chunk_index": chunk["chunk_index"],
                "professor": chunk["professor"],
            }
            for chunk in chunks
        ]
        embeddings = self.model.encode(texts, show_progress_bar=True).tolist()

        batch_size = 64
        for start in range(0, len(texts), batch_size):
            end = start + batch_size
            self.collection.add(
                ids=ids[start:end],
                documents=texts[start:end],
                embeddings=embeddings[start:end],
                metadatas=metadatas[start:end],
            )

        return len(texts)

    def retrieve(self, query: str, top_k: int | None = None) -> list[dict[str, Any]]:
        """Return the top-k most similar chunks for a query."""
        k = top_k or self.top_k
        query_embedding = self.model.encode([query]).tolist()
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=k,
            include=["documents", "metadatas", "distances"],
        )

        retrieved: list[dict[str, Any]] = []
        for doc, metadata, distance in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            retrieved.append(
                {
                    "text": doc,
                    "source": metadata["source"],
                    "chunk_index": metadata["chunk_index"],
                    "professor": metadata["professor"],
                    "distance": distance,
                }
            )
        return retrieved


def build_index() -> ReviewRetriever:
    retriever = ReviewRetriever()
    retriever.embed_and_store()
    return retriever


if __name__ == "__main__":
    retriever = build_index()
    print(f"Stored {retriever.collection.count()} chunks in ChromaDB.")

    test_queries = [
        "What do students say about John Bechtold's ODE class?",
        "What are complaints about Bruce Bukiet's Calculus 3 lectures?",
        "Does Yassine Boubendir use Canvas for grades?",
    ]

    for query in test_queries:
        print("\n" + "=" * 80)
        print(f"Query: {query}")
        for rank, hit in enumerate(retriever.retrieve(query), start=1):
            print(
                f"\n#{rank} distance={hit['distance']:.4f} source={hit['source']}"
            )
            print(hit["text"][:300])
