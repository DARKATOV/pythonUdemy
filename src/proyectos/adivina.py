"""Día 4 · Adivina el número (bucles, condicionales y random)."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from enum import Enum

from rich.markup import escape

from proyectos.io import IO

TITLE = 'Adivina el número'
CONCEPTS = 'while, if/elif, random'

LOWEST, HIGHEST = 1, 100
MAX_TRIES = 8


class Hint(Enum):
    HIGHER = 'Mi número es más alto ↑'
    LOWER = 'Mi número es más bajo ↓'
    CORRECT = '¡Correcto!'


@dataclass
class GuessGame:
    secret: int
    max_tries: int = MAX_TRIES
    tries: list[int] = field(default_factory=list)

    @classmethod
    def new(cls, rng: random.Random | None = None) -> GuessGame:
        return cls(secret=(rng or random.Random()).randint(LOWEST, HIGHEST))

    @property
    def won(self) -> bool:
        return bool(self.tries) and self.tries[-1] == self.secret

    @property
    def finished(self) -> bool:
        return self.won or len(self.tries) >= self.max_tries

    @property
    def tries_left(self) -> int:
        return self.max_tries - len(self.tries)

    def guess(self, number: int) -> Hint:
        if self.finished:
            raise RuntimeError('The game is over')
        if not LOWEST <= number <= HIGHEST:
            raise ValueError(f'Guess must be between {LOWEST} and {HIGHEST}')
        self.tries.append(number)
        if number < self.secret:
            return Hint.HIGHER
        if number > self.secret:
            return Hint.LOWER
        return Hint.CORRECT


def play(io: IO, game: GuessGame, name: str) -> None:
    io.say(
        f'Bueno, {escape(name)}: he pensado un número entre {LOWEST} y {HIGHEST}. '
        f'Tienes {game.max_tries} intentos.'
    )
    while not game.finished:
        hint = game.guess(io.ask_int(f'Intento {len(game.tries) + 1}', minimum=LOWEST, maximum=HIGHEST))
        if hint is not Hint.CORRECT:
            left = game.tries_left
            io.say(
                f'{hint.value}  [dim]({left} {"intento restante" if left == 1 else "intentos restantes"})[/]'
            )
    if game.won:
        tries = len(game.tries)
        how = 'a la primera' if tries == 1 else f'en {tries} intentos'
        io.say(f'[bold green]🎉 ¡Enhorabuena, {escape(name)}! Lo has adivinado {how}.[/]')
    else:
        io.say(f'[bold red]Se acabaron los intentos.[/] El número era [bold]{game.secret}[/].')


def run(io: IO, rng: random.Random | None = None) -> None:
    name = io.ask_text('¿Cómo te llamas?')
    while True:
        play(io, GuessGame.new(rng), name)
        if not io.confirm('¿Otra partida?'):
            return
