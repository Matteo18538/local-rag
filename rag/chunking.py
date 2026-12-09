"""Zerlegt Text in überlappende Abschnitte (Chunks).

Strategie:
1. Markdown-Dokumente zuerst an Überschriften in Abschnitte teilen. Jeder Chunk
   bekommt den Überschriftenpfad vorangestellt (z. B. "[Abschnitt: IT-Richtlinien > Dienstgeräte]"),
   damit er auch ohne Umgebung verständlich ist und besser gefunden wird.
2. Innerhalb eines Abschnitts an Absätzen trennen, zu lange Absätze an Satzgrenzen,
   dann Stücke bis zur Zielgröße zusammenfügen.
3. Das Ende eines Chunks wird als Überlappung an den Anfang des nächsten gesetzt,
   möglichst ab einem Satzanfang, damit Informationen an Chunk-Grenzen nicht verloren gehen.
"""

import re

HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


def _pieces(text: str, size: int) -> list[str]:
    pieces: list[str] = []
    for para in re.split(r"\n\s*\n", text):
        para = para.strip()
        if not para:
            continue
        if len(para) <= size:
            pieces.append(para)
            continue
        for sentence in SENTENCE_END.split(para):
            while len(sentence) > size:          # Notfall: harter Schnitt
                pieces.append(sentence[:size])
                sentence = sentence[size:]
            if sentence:
                pieces.append(sentence)
    return pieces


def _overlap_tail(chunk: str, overlap: int) -> str:
    """Ende des Chunks als Überlappung – ab einem Satzanfang, sonst ab einer Wortgrenze."""
    if overlap <= 0:
        return ""
    tail = chunk[-overlap:]
    if len(tail) == len(chunk):
        return tail
    match = SENTENCE_END.search(tail)
    if match and match.end() < len(tail):
        return tail[match.end():]
    if " " in tail:
        return tail[tail.index(" ") + 1:]
    return tail


def _split_plain(text: str, size: int, overlap: int) -> list[str]:
    chunks: list[str] = []
    current = ""
    for piece in _pieces(text, size):
        if current and len(current) + len(piece) + 2 > size:
            chunks.append(current)
            tail = _overlap_tail(current, overlap)
            current = f"{tail}\n\n{piece}" if tail else piece
        else:
            current = f"{current}\n\n{piece}" if current else piece
    if current:
        chunks.append(current)
    return chunks


def _sections(text: str) -> list[tuple[str, str]]:
    """Teilt Markdown an Überschriften: Liste aus (Überschriftenpfad, Text)."""
    sections: list[tuple[str, str]] = []
    path: dict[int, str] = {}
    lines: list[str] = []

    def flush() -> None:
        body = "\n".join(lines).strip()
        if body:
            sections.append((" > ".join(path[k] for k in sorted(path)), body))
        lines.clear()

    for line in text.splitlines():
        match = HEADING.match(line)
        if match:
            flush()
            level = len(match.group(1))
            path = {k: v for k, v in path.items() if k < level}
            path[level] = match.group(2)
        else:
            lines.append(line)
    flush()
    return sections


def split_text(text: str, size: int = 800, overlap: int = 150) -> list[str]:
    chunks: list[str] = []
    for heading, body in _sections(text):
        prefix = f"[Abschnitt: {heading}]\n" if heading else ""
        chunks.extend(prefix + c for c in _split_plain(body, size, overlap))
    return chunks
