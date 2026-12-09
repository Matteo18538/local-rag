"""Prüft vor dem Start, ob Ollama läuft und die benötigten Modelle installiert sind.

Statt eines Python-Tracebacks bekommt man so eine Meldung, die sagt, was zu tun ist.
"""

from ollama import Client


def _full_name(model: str) -> str:
    """Ollama führt Modelle ohne Tag als ':latest' (bge-m3 -> bge-m3:latest)."""
    return model if ":" in model else f"{model}:latest"


def check_setup(client: Client, required_models: list[str]) -> list[str]:
    """Gibt eine Liste von Problemen zurück (leer = alles in Ordnung)."""
    try:
        installed = {m.model for m in client.list().models}
    except ConnectionError:
        return [
            "Ollama ist nicht erreichbar. Starte Ollama (Startmenü → Ollama) "
            "oder im Terminal mit: ollama serve"
        ]
    return [
        f"Modell '{m}' ist nicht installiert. Herunterladen mit: ollama pull {m}"
        for m in dict.fromkeys(required_models)
        if _full_name(m) not in installed
    ]
