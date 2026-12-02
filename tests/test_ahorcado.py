import random

import pytest

from proyectos import ahorcado
from proyectos.ahorcado import WORDS, Hangman, Outcome, base_letter
from proyectos.io import ScriptedIO


def test_base_letter_removes_accents_but_keeps_ene() -> None:
    assert [base_letter(c) for c in 'áéíóúüñ'] == ['a', 'e', 'i', 'o', 'u', 'u', 'ñ']


def test_guessing_reveals_accented_letters() -> None:
    game = Hangman('tiburón')
    assert game.masked == '_ _ _ _ _ _ _'
    assert game.guess('O') is Outcome.HIT
    assert game.masked == '_ _ _ _ _ ó _'


@pytest.mark.parametrize('letter', ['', 'ab', '1', '?'])
def test_invalid_input_costs_nothing(letter: str) -> None:
    game = Hangman('faro')
    assert game.guess(letter) is Outcome.INVALID
    assert game.lives == 6


def test_repeated_letters_are_not_counted_twice() -> None:
    game = Hangman('faro')
    assert game.guess('a') is Outcome.HIT
    assert game.guess('a') is Outcome.REPEATED
    assert game.guess('z') is Outcome.MISS
    assert game.guess('z') is Outcome.REPEATED
    assert game.lives == 5
    assert not game.won


def test_win_and_lose() -> None:
    won = Hangman('faro')
    for letter in 'faro':
        won.guess(letter)
    assert won.won

    lost = Hangman('faro')
    for letter in 'bcdegh':
        lost.guess(letter)
    assert lost.lost
    assert lost.gallows == ahorcado.GALLOWS[-1]


def test_word_list_uses_valid_letters() -> None:
    assert len(WORDS) == len(set(WORDS))
    for word in WORDS:
        assert {base_letter(c) for c in word} <= ahorcado.ALPHABET, word


def test_run_until_win() -> None:
    io = ScriptedIO(['x', 'f', 'f', '7', 'a', 'r', 'o'])
    ahorcado.run(io, rng=random.Random(_seed_for('faro')))
    assert 'Has ganado' in io.output
    assert 'Esa letra ya la has dicho' in io.output
    assert 'Escribe una sola letra' in io.output


def test_run_until_lose() -> None:
    io = ScriptedIO(list('bcdegh'))
    ahorcado.run(io, rng=random.Random(_seed_for('faro')))
    assert 'Te has quedado sin vidas' in io.output
    assert '«faro»' in io.output


def _seed_for(word: str) -> int:
    return next(seed for seed in range(10_000) if random.Random(seed).choice(WORDS) == word)
