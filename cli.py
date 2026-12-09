"""Kommandozeile.

    python cli.py ingest                     Dokumente aus data/docs einlesen
    python cli.py ask "Wie viele Urlaubstage habe ich?" [--model gemma3:12b] [--sources]
"""

import argparse
import sys

from rag import RagPipeline


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Lokales RAG mit Ollama")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ingest", help="Dokumente neu einlesen")
    ask = sub.add_parser("ask", help="Frage stellen")
    ask.add_argument("frage")
    ask.add_argument("--model", help="Ollama-Modell, z. B. gemma3:12b")
    ask.add_argument("--sources", action="store_true", help="gefundene Auszüge anzeigen")
    args = parser.parse_args()

    rag = RagPipeline()
    problems = rag.check(getattr(args, "model", None))
    if problems:
        print("Kann nicht starten:\n- " + "\n- ".join(problems), file=sys.stderr)
        sys.exit(1)

    if args.cmd == "ingest":
        info = rag.ingest()
        print(f"{info['dateien']} Dateien, {info['chunks']} Chunks eingelesen ({info['sekunden']} s).")
        return

    ans = rag.answer(args.frage, model=args.model)
    print(ans.text)
    print(f"\n— {ans.model} · {ans.seconds} s · {ans.tokens_per_s} Tokens/s")
    if args.sources:
        for i, h in enumerate(ans.hits, start=1):
            print(f"\n[{i}] {h.label} (Distanz {h.distance:.3f})\n{h.text[:300]}…")


if __name__ == "__main__":
    main()
