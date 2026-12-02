"""Día 5 · El ahorcado (funciones y estado)."""

from __future__ import annotations

import random
import unicodedata
from dataclasses import dataclass, field
from enum import Enum

from rich.panel import Panel

from proyectos.io import IO

TITLE = 'El ahorcado'
CONCEPTS = 'funciones, sets, estado del juego'

WORDS = (
    'panadero',
    'dinosaurio',
    'helipuerto',
    'tiburón',
    'compostela',
    'hórreo',
    'percebe',
    'empanada',
    'chubasquero',
    'faro',
    'marisco',
    'gaita',
    'castañas',
    'pulpo',
    'camino',
    'peregrino',
    'catedral',
    'acantilado',
    'bicicleta',
    'murciélago',
    'teclado',
    'programador',
    'variable',
    'función',
    'diccionario',
    'algoritmo',
    'servidor',
    'pantalla',
    'cuaderno',
    'mariposa',
    'montaña',
    'ordenador',
    'galleta',
)

ALPHABET = set('abcdefghijklmnñopqrstuvwxyz')

GALLOWS = (
    '  +---+\n  |   |\n      |\n      |\n      |\n      |\n=========',
    '  +---+\n  |   |\n  O   |\n      |\n      |\n      |\n=========',
    '  +---+\n  |   |\n  O   |\n  |   |\n      |\n      |\n=========',
    '  +---+\n  |   |\n  O   |\n /|   |\n      |\n      |\n=========',
    '  +---+\n  |   |\n  O   |\n /|\\  |\n      |\n      |\n=========',
    '  +---+\n  |   |\n  O   |\n /|\\  |\n /    |\n      |\n=========',
    '  +---+\n  |   |\n  O   |\n /|\\  |\n / \\  |\n      |\n=========',
)


def base_letter(char: str) -> str:
    """Removes accents but keeps ñ: ``á`` → ``a``, ``ñ`` → ``ñ``."""
    if char == 'ñ':
        return char
    return unicodedata.normalize('NFD', char)[0]


class Outcome(Enum):
    HIT = 'hit'
    MISS = 'miss'
    REPEATED = 'repeated'
    INVALID = 'invalid'


@dataclass
class Hangman:
    word: str
    lives: int = len(GALLOWS) - 1
    guessed: set[str] = field(default_factory=set)
    misses: list[str] = field(default_factory=list)

    @classmethod
    def new(cls, rng: random.Random | None = None) -> Hangman:
        return cls((rng or random.Random()).choice(WORDS))

    @property
    def letters(self) -> set[str]:
        return {base_letter(char) for char in self.word}

    @property
    def masked(self) -> str:
        return ' '.join(char if base_letter(char) in self.guessed else '_' for char in self.word)

    @property
    def won(self) -> bool:
        return self.letters <= self.guessed

    @property
    def lost(self) -> bool:
        return self.lives == 0

    @property
    def gallows(self) -> str:
        return GALLOWS[len(GALLOWS) - 1 - self.lives]

    def guess(self, letter: str) -> Outcome:
        letter = letter.strip().lower()
        if len(letter) != 1:
            return Outcome.INVALID
        letter = base_letter(letter)
        if letter not in ALPHABET:
            return Outcome.INVALID
        if letter in self.guessed or letter in self.misses:
            return Outcome.REPEATED
        if letter in self.letters:
            self.guessed.add(letter)
            return Outcome.HIT
        self.misses.append(letter)
        self.lives -= 1
        return Outcome.MISS


MESSAGES = {
    Outcome.HIT: '[green]¡Bien! Está en la palabra.[/]',
    Outcome.MISS: '[red]No está.[/]',
    Outcome.REPEATED: '[yellow]Esa letra ya la has dicho.[/]',
    Outcome.INVALID: '[yellow]Escribe una sola letra.[/]',
}


def board(game: Hangman) -> Panel:
    misses = ' '.join(game.misses) or '–'
    return Panel.fit(
        f'{game.gallows}\n\n[bold]{game.masked}[/]\n\nFallos: {misses}   Vidas: {"♥" * game.lives}',
        title='Ahorcado',
    )


def run(io: IO, rng: random.Random | None = None) -> None:
    game = Hangman.new(rng)
    io.say(f'Adivina la palabra de [bold]{len(game.word)}[/] letras.')
    while not (game.won or game.lost):
        io.say(board(game))
        io.say(MESSAGES[game.guess(io.ask('Elige una letra'))])
    io.say(board(game))
    if game.won:
        io.say(f'[bold green]🎉 ¡Has ganado! La palabra era «{game.word}».[/]')
    else:
        io.say(f'[bold red]Te has quedado sin vidas.[/] La palabra era «{game.word}».')
