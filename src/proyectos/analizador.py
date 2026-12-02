"""Día 3 · Analizador de texto (métodos de strings, listas y diccionarios)."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass

from rich.markup import escape
from rich.table import Table

from proyectos.io import IO

TITLE = 'Analizador de texto'
CONCEPTS = 'métodos de strings, listas, diccionarios'

WORD = re.compile(r"[^\W\d_]+(?:['’-][^\W\d_]+)*")


@dataclass(frozen=True)
class TextReport:
    letter_counts: dict[str, int]
    word_count: int
    first_letter: str | None
    last_letter: str | None
    reversed_words: str
    mentions_python: bool
    top_words: list[tuple[str, int]]


def analyze(text: str, letters: list[str]) -> TextReport:
    """Counts letters (case-insensitive), words and other facts about ``text``."""
    lower = text.lower()
    words = WORD.findall(lower)
    alphabetic = [char for char in lower if char.isalpha()]
    return TextReport(
        letter_counts={letter.lower(): lower.count(letter.lower()) for letter in letters},
        word_count=len(words),
        first_letter=alphabetic[0] if alphabetic else None,
        last_letter=alphabetic[-1] if alphabetic else None,
        reversed_words=' '.join(reversed(text.split())),
        mentions_python='python' in words,
        top_words=Counter(word for word in words if len(word) > 3).most_common(3),
    )


def run(io: IO) -> None:
    text = io.ask_text('Escribe un texto')
    letters = [io.ask_text(f'Letra {n} que quieres contar')[:1] for n in (1, 2, 3)]
    report = analyze(text, letters)

    table = Table(title='Análisis', show_header=False, title_style='bold')
    for letter, count in report.letter_counts.items():
        table.add_row(f'Letra «{escape(letter)}»', f'{count} {"vez" if count == 1 else "veces"}')
    table.add_row('Palabras', str(report.word_count))
    table.add_row('Primera y última letra', f'{report.first_letter or "–"} · {report.last_letter or "–"}')
    table.add_row('Al revés', escape(report.reversed_words) or '–')
    table.add_row('¿Menciona Python?', 'sí' if report.mentions_python else 'no')
    if report.top_words:
        table.add_row('Más repetidas', escape(', '.join(f'{word} ({n})' for word, n in report.top_words)))
    io.say(table)
