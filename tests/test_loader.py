from rag.loader import load_documents


def test_liest_markdown_und_text_und_ignoriert_rest(tmp_path):
    (tmp_path / "a.md").write_text("# Titel\n\nInhalt A", encoding="utf-8")
    (tmp_path / "unter").mkdir()
    (tmp_path / "unter" / "b.txt").write_text("Inhalt B", encoding="utf-8")
    (tmp_path / "bild.png").write_bytes(b"\x89PNG")
    (tmp_path / "leer.md").write_text("   ", encoding="utf-8")

    pages = load_documents(tmp_path)

    assert [p.source for p in pages] == ["a.md", "unter/b.txt"]
    assert all(p.page is None for p in pages)
    assert "Inhalt A" in pages[0].text
