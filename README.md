# Lokales RAG – Fragen an eigene Dokumente, ohne Cloud

Eine Retrieval-Augmented-Generation-Anwendung (RAG), die vollständig auf einem Heim-PC läuft.
Dokumente (PDF, Markdown, Text) werden eingelesen, in Abschnitte zerlegt, als Vektoren gespeichert
und von einem lokalen Sprachmodell zur Beantwortung von Fragen genutzt – **mit Quellenangabe und
ohne dass Daten den Rechner verlassen**.

![Web-Oberfläche mit Antwort und Quellenangabe](docs/screenshot.jpg)

## Architektur

```
 Dokumente (PDF/MD/TXT)
        │  loader.py
        ▼
 Chunking (Überschriften → Absätze → Sätze, 800 Zeichen,     chunking.py
           150 Überlappung ab Satzanfang, Abschnittspfad als Präfix)
        │
        ▼
 Embeddings: bge-m3 (Ollama) ──► ChromaDB (persistent)       store.py
                                     │
 Frage ──► Embedding ──► Top-k-Suche ┘
        │
        ▼
 Prompt mit nummerierten Auszügen + Regeln gegen Halluzination
        │
        ▼
 Lokales LLM (qwen3:8b / gemma3:12b / …) via Ollama          pipeline.py
        │
        ▼
 Antwort mit Quellen [1][2]  ──►  CLI (cli.py) oder Web-UI (app.py, Streamlit)
```

## Hardware & Modellwahl

| Komponente | Wert |
|---|---|
| GPU | NVIDIA RTX 3070, 8 GB VRAM |
| RAM | 64 GB |
| CPU | AMD Ryzen 5 5600X |

Der begrenzende Faktor ist der Grafikspeicher. Daraus folgen die Entscheidungen:

- **Quantisierte Modelle (4 Bit, Q4_K_M):** Ein 8-B-Modell braucht so ca. 5 GB statt 16 GB und passt komplett in den VRAM.
- **qwen3:8b als Standard:** gutes Deutsch, passt vollständig auf die GPU (gemessen ~55 Tokens/s).
  Der „Thinking"-Modus wird abgeschaltet – für RAG unnötig und deutlich langsamer.
- **bge-m3 für Embeddings:** mehrsprachig, funktioniert mit deutschen Texten deutlich besser als rein englische Embedding-Modelle.
- **Größere Modelle (z. B. gemma3:12b)** laufen teilweise im Arbeitsspeicher – langsamer, aber vergleichbar (siehe Benchmark).
- **Kontextfenster auf 8192 Tokens** erhöht, damit 5 Auszüge plus Frage sicher hineinpassen.

## Maßnahmen gegen Halluzinationen

- Systemprompt erlaubt nur Informationen aus den Auszügen, kein Allgemeinwissen.
- Feste Ablehnungsformel („Dazu finde ich in den Dokumenten keine Angabe."), die sich automatisch prüfen lässt.
- Pflicht zur Quellenangabe pro Aussage; die UI zeigt die verwendeten Auszüge mit Distanzwert an.
- Niedrige Temperatur (0.2).
- Der Benchmark enthält bewusst **nicht beantwortbare Fragen**, um Halluzinationen messbar zu machen.

## Installation

Voraussetzungen: [Ollama](https://ollama.com) und Python 3.11+.

```powershell
ollama pull bge-m3
ollama pull qwen3:8b
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

> **Windows-Hinweis:** Liegt das Projekt in einem sehr tief verschachtelten Ordner, schlägt der Import von
> ChromaDB (genauer: `grpc`) mit „Dateiname oder Erweiterung ist zu lang" fehl. Lösung: Projekt bzw. `.venv`
> unter einem kurzen Pfad anlegen (z. B. `C:\dev\lokales-rag`).

## Benutzung

```powershell
python cli.py ingest                                   # Dokumente aus data/docs einlesen
python cli.py ask "Wie viele Urlaubstage habe ich?" --sources
python cli.py ask "..." --model gemma3:12b             # anderes Modell
streamlit run app.py                                   # Web-Oberfläche
```

Eigene Dokumente einfach in `data/docs/` ablegen und neu einlesen. Die mitgelieferten Dateien
beschreiben eine **fiktive** Firma und dienen nur als Testdaten; eigene Dateien werden per
`.gitignore` nicht veröffentlicht.

Konfiguration in [`config.py`](config.py) oder per Umgebungsvariable (`RAG_CHAT_MODEL`, `RAG_EMBED_MODEL`, `RAG_DOCS_DIR`).

## Tests

```powershell
pip install -r requirements-dev.txt
pytest
```

Die Unit-Tests prüfen Chunking (keine verlorenen Inhalte, Überlappung, Größengrenzen, Überschriften),
das Einlesen, den Prompt-Aufbau und die Startprüfung. Sie laufen ohne Ollama. Die inhaltliche Qualität der Antworten misst der
Benchmark (siehe unten).

## Projektstruktur

```
config.py            Einstellungen (Modelle, Chunk-Größe, top-k, Kontextfenster)
rag/loader.py        PDF/MD/TXT einlesen
rag/chunking.py      Text in überlappende Abschnitte zerlegen
rag/store.py         ChromaDB + Embeddings über Ollama
rag/pipeline.py      Suche, Prompt, Antwortgenerierung
rag/health.py        Startprüfung: Ollama erreichbar, Modelle installiert?
cli.py               Kommandozeile
app.py               Streamlit-Oberfläche
bench/               Testfragen und Modellvergleich
tests/               Unit-Tests
```

Änderungen pro Version: siehe [CHANGELOG.md](CHANGELOG.md).

## Modellvergleich

```powershell
python bench/benchmark.py qwen3:8b gemma3:12b llama3.2:3b
```

Für jede der 10 Testfragen aus [`bench/fragen.json`](bench/fragen.json) wird gemessen:

| Kennzahl | Bedeutung |
|---|---|
| Retrieval-Treffer | Ist die richtige Quelldatei unter den gefundenen Auszügen? |
| Stichwort-Abdeckung | Anteil erwarteter Fakten in der Antwort |
| Korrekte Ablehnung | Sagt das Modell bei unbeantwortbaren Fragen ehrlich „keine Angabe"? |
| Antwortzeit / Tokens/s | Geschwindigkeit auf der oben genannten Hardware |

Ergebnisse landen in `bench/ergebnisse.md`.

### Ergebnisse (Dezember 2026, RTX 3070 / 8 GB)

| Modell | Größe (Q4) | Retrieval-Treffer | Stichwort-Abdeckung | Korrekte Ablehnung | Antwortzeit (Median) | Tokens/s |
|---|---|---|---|---|---|---|
| **qwen3:8b** | 5,2 GB | 8/8 | **100 %** | 2/2 | 5,7 s | **56** |
| gemma3:12b | 8,2 GB | 8/8 | **100 %** | 2/2 | 5,1 s | 7 |
| llama3.2:3b | 2,0 GB | 8/8 | 56 % | 2/2 | 0,3 s | 127 |

**Erkenntnisse**

- **Das Retrieval ist nicht der Engpass:** Bei allen Modellen lag die richtige Quelle in den Auszügen –
  Unterschiede entstehen erst bei der Antwortgenerierung.
- **Das 3-B-Modell ist schnell, aber unzuverlässig:** Es antwortete zweimal „keine Angabe", obwohl die
  Information im Kontext stand, und gab einmal einen falschen Teilaspekt wieder. Die strikte
  Anti-Halluzinations-Regel führt bei kleinen Modellen zu *übervorsichtigen* Ablehnungen.
- **gemma3:12b passt nicht vollständig in 8 GB VRAM:** Teile laufen auf der CPU, dadurch nur ~7 Tokens/s.
  Die Antwortzeit bleibt nur deshalb niedrig, weil die Antworten sehr kurz sind.
- **qwen3:8b ist der beste Kompromiss** für diese Hardware: volle Qualität im Test bei voller GPU-Geschwindigkeit.

Einschränkung: 10 Fragen auf kleinen, sauberen Testdokumenten – die Werte zeigen Tendenzen, keine allgemeine Rangliste.

## Grenzen & mögliche Erweiterungen

- Stichwort-Bewertung ist grob; besser wäre ein Bewertungsmodell („LLM as a judge") oder manuelle Bewertung.
- Keine Hybrid-Suche (Vektor + Volltext/BM25) und kein Re-Ranking – beides verbessert die Trefferqualität.
- Gescannte PDFs ohne Textebene bräuchten OCR.
- Beim Neueinlesen wird der Index komplett neu aufgebaut (für kleine Dokumentmengen ausreichend).

## Technologien

Python · Ollama · Qwen3 / Gemma 3 · bge-m3 · ChromaDB · Streamlit · pypdf
