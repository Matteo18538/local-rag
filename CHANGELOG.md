# Changelog

Format angelehnt an [Keep a Changelog](https://keepachangelog.com/de/1.1.0/), Versionierung nach [SemVer](https://semver.org/lang/de/).

## [0.2.0] – 2026-12-09

### Hinzugefügt
- **Startprüfung** (`rag/health.py`): CLI und Web-Oberfläche prüfen vor dem Start, ob Ollama erreichbar ist
  und die benötigten Modelle installiert sind. Statt eines Python-Tracebacks erscheint eine Meldung mit
  dem passenden Befehl (z. B. `ollama pull gemma3:12b`).

### Verbessert
- **Chunking nach Überschriften:** Markdown-Dokumente werden zuerst an Überschriften geteilt; jeder Chunk
  trägt seinen Abschnittspfad als Präfix (z. B. `[Abschnitt: IT-Richtlinien > Dienstgeräte]`).
  Chunks mischen keine Abschnitte mehr und sind ohne Umgebung verständlich.
- **Überlappung ab Satzanfang:** Die Überlappung zwischen Chunks beginnt an einer Satzgrenze statt
  mitten im Satz.
- Benchmark mit qwen3:8b danach unverändert bei 8/8 Treffern, 100 % Stichwort-Abdeckung, 2/2 korrekten Ablehnungen.
  Die Index-Größe für die Beispieldokumente stieg von 8 auf 15 kleinere, thematisch saubere Chunks.

### Hinweis
- Nach dem Update den Index neu aufbauen: `python cli.py ingest`.

## [0.1.0] – 2026-12-09

### Hinzugefügt
- RAG-Pipeline: Einlesen von PDF/Markdown/Text, Chunking mit Überlappung, Embeddings (bge-m3) in ChromaDB.
- Antworten mit Quellenangaben und Regeln gegen Halluzinationen.
- Kommandozeile (`cli.py`) und Streamlit-Oberfläche (`app.py`).
- Benchmark zum Vergleich lokaler Modelle, Unit-Tests.
