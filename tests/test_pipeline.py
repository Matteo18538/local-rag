from rag.pipeline import SYSTEM_PROMPT, RagPipeline
from rag.store import Chunk, Hit


def test_prompt_nummeriert_auszuege_mit_quelle():
    hits = [
        Hit("handbuch.md", None, "30 Tage Urlaub.", 0.5),
        Hit("bericht.pdf", 3, "Umsatz stieg.", 0.7),
    ]
    messages = RagPipeline.build_messages("Wie viel Urlaub?", hits)

    assert messages[0] == {"role": "system", "content": SYSTEM_PROMPT}
    user = messages[1]["content"]
    assert "[1] (Quelle: handbuch.md)\n30 Tage Urlaub." in user
    assert "[2] (Quelle: bericht.pdf, S. 3)\nUmsatz stieg." in user
    assert user.rstrip().endswith("Frage: Wie viel Urlaub?")


def test_systemprompt_enthaelt_pruefbare_ablehnungsformel():
    # Der Benchmark erkennt Ablehnungen an genau dieser Formel.
    assert "Dazu finde ich in den Dokumenten keine Angabe." in SYSTEM_PROMPT


def test_chunk_id_ist_stabil_und_eindeutig():
    a = Chunk("x.md", None, 0, "Text")
    assert a.id == Chunk("x.md", None, 0, "anderer Text").id   # ID hängt an Position, nicht Inhalt
    assert a.id != Chunk("x.md", None, 1, "Text").id
    assert a.id != Chunk("y.md", None, 0, "Text").id
