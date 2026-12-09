"""RAG-Pipeline: Einlesen -> Suchen -> Prompt bauen -> lokales LLM antworten lassen."""

import time
from collections.abc import Iterator
from dataclasses import dataclass, field

from ollama import ResponseError

from config import SETTINGS, Settings

from .chunking import split_text
from .health import check_setup
from .loader import load_documents
from .store import Chunk, Hit, VectorStore

SYSTEM_PROMPT = """Du beantwortest Fragen ausschließlich auf Basis der bereitgestellten Dokumentauszüge.

Regeln:
- Verwende nur Informationen aus den Auszügen. Erfinde nichts und ergänze kein Allgemeinwissen.
- Wenn die Auszüge die Frage nicht beantworten, antworte genau: "Dazu finde ich in den Dokumenten keine Angabe."
- Belege jede Aussage mit der Nummer des Auszugs in eckigen Klammern, z. B. [1] oder [2][3].
- Antworte auf Deutsch, knapp und sachlich."""


@dataclass
class Answer:
    text: str
    hits: list[Hit]
    model: str
    seconds: float = 0.0
    tokens: int = 0
    tokens_per_s: float = 0.0
    extra: dict = field(default_factory=dict)


class RagPipeline:
    def __init__(self, settings: Settings = SETTINGS):
        self.s = settings
        self.store = VectorStore(settings)
        self.llm = self.store.ollama

    def check(self, chat_model: str | None = None) -> list[str]:
        """Probleme mit Ollama oder fehlenden Modellen (leere Liste = alles bereit)."""
        return check_setup(self.llm, [self.s.embed_model, chat_model or self.s.chat_model])

    # ---------- Einlesen ----------
    def ingest(self, reset: bool = True) -> dict:
        self.s.docs_dir.mkdir(parents=True, exist_ok=True)
        pages = load_documents(self.s.docs_dir)
        chunks = [
            Chunk(p.source, p.page, i, text)
            for p in pages
            for i, text in enumerate(split_text(p.text, self.s.chunk_size, self.s.chunk_overlap))
        ]
        if reset:
            self.store.reset()
        start = time.perf_counter()
        self.store.add(chunks)
        return {
            "dateien": len({p.source for p in pages}),
            "chunks": len(chunks),
            "sekunden": round(time.perf_counter() - start, 1),
        }

    # ---------- Suchen ----------
    def retrieve(self, question: str, k: int | None = None) -> list[Hit]:
        return self.store.search(question, k or self.s.top_k)

    @staticmethod
    def build_messages(question: str, hits: list[Hit]) -> list[dict]:
        context = "\n\n".join(f"[{i}] (Quelle: {h.label})\n{h.text}" for i, h in enumerate(hits, start=1))
        user = f"Dokumentauszüge:\n\n{context}\n\n---\nFrage: {question}"
        return [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user}]

    # ---------- Antworten ----------
    def _chat(self, model: str, messages: list[dict], stream: bool):
        kwargs = dict(
            model=model,
            messages=messages,
            stream=stream,
            options={"num_ctx": self.s.num_ctx, "temperature": self.s.temperature},
        )
        try:
            # Denkmodus (z. B. bei Qwen3) aus: schneller, und für RAG nicht nötig.
            return self.llm.chat(**kwargs, think=False)
        except ResponseError as err:
            if "think" not in str(err).lower():
                raise
            return self.llm.chat(**kwargs)

    def answer(self, question: str, model: str | None = None, k: int | None = None) -> Answer:
        model = model or self.s.chat_model
        hits = self.retrieve(question, k)
        start = time.perf_counter()
        res = self._chat(model, self.build_messages(question, hits), stream=False)
        tokens = res.eval_count or 0
        gen_s = (res.eval_duration or 0) / 1e9
        return Answer(
            text=res.message.content.strip(),
            hits=hits,
            model=model,
            seconds=round(time.perf_counter() - start, 2),
            tokens=tokens,
            tokens_per_s=round(tokens / gen_s, 1) if gen_s else 0.0,
        )

    def stream(self, question: str, hits: list[Hit], model: str | None = None, stats: dict | None = None) -> Iterator[str]:
        """Gibt die Antwort stückweise zurück (für die Web-Oberfläche). Statistik landet in `stats`."""
        for part in self._chat(model or self.s.chat_model, self.build_messages(question, hits), stream=True):
            if part.message.content:
                yield part.message.content
            if part.done and stats is not None:
                gen_s = (part.eval_duration or 0) / 1e9
                stats["tokens"] = part.eval_count or 0
                stats["tokens_per_s"] = round(stats["tokens"] / gen_s, 1) if gen_s else 0.0

    def available_models(self) -> list[str]:
        names = [m.model for m in self.llm.list().models]
        return sorted(n for n in names if not n.startswith(self.s.embed_model))
