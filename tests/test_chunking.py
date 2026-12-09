from rag.chunking import split_text


def test_kurzer_text_bleibt_ein_chunk():
    assert split_text("Ein kurzer Absatz.", size=100, overlap=20) == ["Ein kurzer Absatz."]


def test_leerer_text_ergibt_keine_chunks():
    assert split_text("   \n\n  ", size=100, overlap=20) == []


def test_chunks_halten_groesse_ungefaehr_ein():
    text = "\n\n".join(f"Absatz {i} " + "wort " * 30 for i in range(20))
    chunks = split_text(text, size=300, overlap=50)
    assert len(chunks) > 1
    # Überlappung darf die Grenze leicht überschreiten, aber nicht um mehr als die Überlappung
    assert all(len(c) <= 300 + 50 + 2 for c in chunks)


def test_ueberlappung_wiederholt_ende_des_vorherigen_chunks():
    text = "\n\n".join(f"Satz Nummer {i} mit etwas Inhalt." for i in range(30))
    chunks = split_text(text, size=200, overlap=60)
    for prev, nxt in zip(chunks, chunks[1:]):
        first_line = nxt.split("\n\n")[0]
        assert first_line in prev, "Anfang des Folge-Chunks sollte aus dem Vorgänger stammen"


def test_kein_inhalt_geht_verloren():
    absaetze = [f"Fakt {i}: Der Wert ist {i * 7}." for i in range(40)]
    chunks = split_text("\n\n".join(absaetze), size=150, overlap=30)
    gesamt = "\n".join(chunks)
    assert all(a in gesamt for a in absaetze)


def test_chunks_bekommen_ueberschriftenpfad():
    text = "# Handbuch\n\nEinleitung.\n\n## Urlaub\n\n30 Tage.\n\n### Resturlaub\n\nBis 31. März.\n\n## Homeoffice\n\nDrei Tage."
    assert split_text(text, size=200, overlap=0) == [
        "[Abschnitt: Handbuch]\nEinleitung.",
        "[Abschnitt: Handbuch > Urlaub]\n30 Tage.",
        "[Abschnitt: Handbuch > Urlaub > Resturlaub]\nBis 31. März.",
        "[Abschnitt: Handbuch > Homeoffice]\nDrei Tage.",
    ]


def test_abschnitte_werden_nicht_vermischt():
    text = "## A\n\nInhalt von A.\n\n## B\n\nInhalt von B."
    chunks = split_text(text, size=500, overlap=100)
    assert len(chunks) == 2
    assert "B" not in chunks[0].split("\n", 1)[1]


def test_text_ohne_ueberschriften_bekommt_kein_praefix():
    assert split_text("Nur ein Absatz.", size=100, overlap=20) == ["Nur ein Absatz."]


def test_ueberlappung_beginnt_an_satzanfang():
    text = "\n\n".join(f"Dies ist Satz Nummer {i} im Text." for i in range(20))
    chunks = split_text(text, size=120, overlap=50)
    for nxt in chunks[1:]:
        assert nxt.startswith("Dies ist Satz"), nxt


def test_ueberlanger_satz_wird_hart_geschnitten():
    chunks = split_text("x" * 1000, size=300, overlap=0)
    assert all(len(c) <= 300 for c in chunks)
    assert "".join(chunks) == "x" * 1000
