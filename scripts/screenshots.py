"""Regenerates the README screenshots: ``uv run python scripts/screenshots.py``."""

from __future__ import annotations

import contextlib
import io
import os
import tempfile
from collections.abc import Callable
from pathlib import Path

from rich.console import Console
from rich.terminal_theme import MONOKAI

from proyectos import ahorcado, cli, comisiones, recetario
from proyectos.io import IO, ScriptedIO

OUT = Path(__file__).resolve().parent.parent / 'docs' / 'screenshots'


Session = Callable[[IO], object]


def capture(name: str, title: str, answers: list[str], session: Session, width: int = 78) -> None:
    console = Console(
        record=True, width=width, force_terminal=True, color_system='truecolor', file=io.StringIO()
    )
    with contextlib.suppress(EOFError):  # a game still in progress is fine
        session(ScriptedIO(answers, console))
    console.save_svg(str(OUT / f'{name}.svg'), title=title, theme=MONOKAI)
    print(f'docs/screenshots/{name}.svg')


def hangman_in_progress(io: IO) -> None:
    game = ahorcado.Hangman('compostela')
    for letter in 'aeoxcpz':
        game.guess(letter)
    io.say(ahorcado.board(game))
    io.say(ahorcado.MESSAGES[game.guess(io.ask('Elige una letra'))])
    io.say(ahorcado.board(game))


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    capture('menu', 'proyectos', ['0'], lambda io: cli.main([], io))
    capture('ahorcado', 'proyectos ahorcado', ['s'], hangman_in_progress, width=60)
    capture('comisiones', 'proyectos comisiones', ['Ato', 'mucho', '12.345,67'], comisiones.run, width=60)
    with tempfile.TemporaryDirectory() as home:
        os.environ['HOME'] = home  # shows ~/Recetas without touching the real one
        capture('recetario', 'proyectos recetario', ['1', '3', '1'], recetario.run, width=78)
