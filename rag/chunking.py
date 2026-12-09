"""Zerlegt Text in überlappende Abschnitte (Chunks).

Strategie: erst an Absätzen trennen, zu lange Absätze an Satzgrenzen,
dann Stücke bis zur Zielgröße zusammenfügen. Das Ende eines Chunks wird
als Überlappung an den Anfang des nächsten gesetzt, damit Informationen
an Chunk-Grenzen nicht verloren gehen.
"""

import re


def _pieces(text: str, size: int) -> list[str]:
    pieces: list[str] = []
    for para in re.split(r"\n\s*\n", text):
        para = para.strip()
        if not para:
            continue
        if len(para) <= size:
            pieces.append(para)
            continue
        for sentence in re.split(r"(?<=[.!?])\s+", para):
            while len(sentence) > size:          # Notfall: harter Schnitt
                pieces.append(sentence[:size])
                sentence = sentence[size:]
            if sentence:
                pieces.append(sentence)
    return pieces


def split_text(text: str, size: int = 800, overlap: int = 150) -> list[str]:
    chunks: list[str] = []
    current = ""
    for piece in _pieces(text, size):
        if current and len(current) + len(piece) + 2 > size:
            chunks.append(current)
            tail = current[-overlap:] if overlap else ""
            if " " in tail:                       # an Wortgrenze beginnen
                tail = tail[tail.index(" ") + 1:]
            current = f"{tail}\n\n{piece}" if tail else piece
        else:
            current = f"{current}\n\n{piece}" if current else piece
    if current:
        chunks.append(current)
    return chunks
