"""Zentrale Einstellungen. Werte lassen sich per Umgebungsvariable überschreiben."""

import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Settings:
    ollama_host: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    chat_model: str = os.getenv("RAG_CHAT_MODEL", "qwen3:8b")
    embed_model: str = os.getenv("RAG_EMBED_MODEL", "bge-m3")

    docs_dir: Path = field(default_factory=lambda: Path(os.getenv("RAG_DOCS_DIR", ROOT / "data" / "docs")))
    db_dir: Path = ROOT / "data" / "chroma"
    collection: str = "dokumente"

    chunk_size: int = 800      # Zeichen pro Chunk
    chunk_overlap: int = 150   # Überlappung zwischen Chunks
    top_k: int = 5             # Anzahl Chunks, die ins Prompt kommen

    num_ctx: int = 8192        # Kontextfenster des Modells (Ollama-Default ist kleiner)
    temperature: float = 0.2   # niedrig = sachlicher, weniger "kreativ"


SETTINGS = Settings()
