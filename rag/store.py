"""Vektordatenbank (ChromaDB) mit Embeddings aus Ollama."""

import hashlib
from dataclasses import dataclass

import chromadb
from ollama import Client

from config import Settings


@dataclass
class Chunk:
    source: str
    page: int | None
    index: int
    text: str

    @property
    def id(self) -> str:
        key = f"{self.source}|{self.page}|{self.index}"
        return hashlib.sha1(key.encode()).hexdigest()


@dataclass
class Hit:
    source: str
    page: int | None
    text: str
    distance: float

    @property
    def label(self) -> str:
        return f"{self.source}, S. {self.page}" if self.page else self.source


class VectorStore:
    def __init__(self, settings: Settings, client: Client | None = None):
        self.s = settings
        self.ollama = client or Client(host=settings.ollama_host)
        self.db = chromadb.PersistentClient(path=str(settings.db_dir))
        self.col = self._collection()

    def _collection(self):
        # Embeddings berechnen wir selbst über Ollama, daher keine Chroma-Embedding-Funktion.
        return self.db.get_or_create_collection(self.s.collection, embedding_function=None)

    def embed(self, texts: list[str]) -> list[list[float]]:
        return self.ollama.embed(model=self.s.embed_model, input=texts).embeddings

    def reset(self) -> None:
        if self.s.collection in [c if isinstance(c, str) else c.name for c in self.db.list_collections()]:
            self.db.delete_collection(self.s.collection)
        self.col = self._collection()

    def add(self, chunks: list[Chunk], batch_size: int = 32) -> None:
        for start in range(0, len(chunks), batch_size):
            batch = chunks[start:start + batch_size]
            self.col.upsert(
                ids=[c.id for c in batch],
                documents=[c.text for c in batch],
                embeddings=self.embed([c.text for c in batch]),
                metadatas=[{"source": c.source, "page": c.page or 0, "index": c.index} for c in batch],
            )

    def count(self) -> int:
        return self.col.count()

    def search(self, query: str, k: int) -> list[Hit]:
        if self.count() == 0:
            return []
        res = self.col.query(query_embeddings=self.embed([query]), n_results=min(k, self.count()))
        return [
            Hit(meta["source"], meta["page"] or None, doc, dist)
            for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0])
        ]
