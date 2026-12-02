import random

import pytest

from proyectos import adivina
from proyectos.adivina import GuessGame, Hint
from proyectos.io import ScriptedIO


def test_hints_point_to_the_secret() -> None:
    game = GuessGame(secret=42)
    assert game.guess(10) is Hint.HIGHER
    assert game.guess(90) is Hint.LOWER
    assert game.guess(42) is Hint.CORRECT
    assert game.won
    assert game.finished
    assert game.tries_left == 5


def test_game_ends_after_max_tries() -> None:
    game = GuessGame(secret=1, max_tries=2)
    game.guess(50)
    game.guess(60)
    assert game.finished
    assert not game.won
    with pytest.raises(RuntimeError):
        game.guess(1)


def test_guesses_outside_the_range_are_rejected() -> None:
    with pytest.raises(ValueError, match='between'):
        GuessGame(secret=5).guess(101)


def test_secret_is_always_between_1_and_100() -> None:
    rng = random.Random(0)
    secrets = {GuessGame.new(rng).secret for _ in range(2000)}
    assert min(secrets) == 1
    assert max(secrets) == 100


def test_run_win_then_lose_then_quit() -> None:
    secrets = iter([30, 77])

    class FixedRandom(random.Random):
        def randint(self, a: int, b: int) -> int:
            return next(secrets)

    answers = ['Ato', 'cincuenta', '50', '30', 's', *['1'] * 8, 'n']
    io = ScriptedIO(answers)
    adivina.run(io, FixedRandom())
    assert 'Lo has adivinado en 2 intentos' in io.output
    assert '«cincuenta» no es un número entero.' in io.output
    assert 'El número era 77' in io.output
    assert '1 intento restante' in io.output
    assert '30' not in io.output.split('Intento 1')[0], 'the secret is never shown before playing'
