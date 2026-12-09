"""Vergleicht mehrere lokale Modelle auf denselben Testfragen.

    python bench/benchmark.py qwen3:8b gemma3:12b llama3.2:3b

Gemessen wird:
- Retrieval-Treffer: Ist die erwartete Quelle unter den gefundenen Auszügen?
- Stichwort-Abdeckung: Anteil erwarteter Fakten (Stichworte), die in der Antwort vorkommen.
- Korrekte Ablehnung: Bei nicht beantwortbaren Fragen sagt das Modell, dass es nichts findet,
  statt zu halluzinieren.
- Geschwindigkeit: Sekunden pro Antwort und Tokens pro Sekunde.

Ergebnis: Tabelle in der Konsole und in bench/ergebnisse.md
"""

import json
import statistics
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rag import RagPipeline  # noqa: E402

HERE = Path(__file__).resolve().parent
REFUSAL = "keine angabe"


def run(models: list[str]) -> str:
    rag = RagPipeline()
    questions = json.loads((HERE / "fragen.json").read_text(encoding="utf-8"))
    rows = []
    details = []
    for model in models:
        print(f"\n=== {model} ===")
        rag.answer("Aufwärmen", model=model)          # Modell in den Grafikspeicher laden
        retrieval, coverage, refusals, secs, tps = [], [], [], [], []
        for q in questions:
            ans = rag.answer(q["frage"], model=model)
            text = ans.text.lower()
            if q["beantwortbar"]:
                retrieval.append(any(h.source == q["quelle"] for h in ans.hits))
                found = [kw for kw in q["stichworte"] if kw.lower() in text]
                coverage.append(len(found) / len(q["stichworte"]))
                ok = f"{len(found)}/{len(q['stichworte'])}"
            else:
                refusals.append(REFUSAL in text)
                ok = "abgelehnt" if refusals[-1] else "HALLUZINIERT?"
            secs.append(ans.seconds)
            tps.append(ans.tokens_per_s)
            print(f"  {ok:>13}  {ans.seconds:5.1f}s  {q['frage']}")
            details.append(f"| {model} | {q['frage']} | {ok} | {ans.text.replace(chr(10), ' ')[:200]} |")
        rows.append(
            f"| {model} | {sum(retrieval)}/{len(retrieval)} | {statistics.mean(coverage):.0%} | "
            f"{sum(refusals)}/{len(refusals)} | {statistics.median(secs):.1f} s | {statistics.median(tps):.0f} |"
        )

    table = "\n".join([
        "| Modell | Retrieval-Treffer | Stichwort-Abdeckung | Korrekte Ablehnung | Antwortzeit (Median) | Tokens/s (Median) |",
        "|---|---|---|---|---|---|",
        *rows,
    ])
    report = (
        f"# Modellvergleich ({date.today().isoformat()})\n\n"
        f"Embeddings: `{rag.s.embed_model}` · top-k: {rag.s.top_k} · Kontext: {rag.s.num_ctx} Tokens\n\n"
        f"{table}\n\n## Einzelantworten\n\n| Modell | Frage | Bewertung | Antwort (gekürzt) |\n|---|---|---|---|\n"
        + "\n".join(details) + "\n"
    )
    (HERE / "ergebnisse.md").write_text(report, encoding="utf-8")
    return table


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("\n" + run(sys.argv[1:] or ["qwen3:8b"]))
    print("\nGespeichert in bench/ergebnisse.md")
