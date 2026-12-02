from decimal import Decimal

import pytest

from proyectos.io import RichIO, ScriptedIO


def test_ask_int_reasks_until_valid() -> None:
    io = ScriptedIO(['abc', '200', '42'])
    assert io.ask_int('Número', minimum=1, maximum=100) == 42
    assert '«abc» no es un número entero.' in io.output
    assert 'Elige un número entre 1 y 100.' in io.output


@pytest.mark.parametrize(
    ('text', 'expected'),
    [('1234.5', '1234.5'), ('1.234,56', '1234.56'), ('1 000 €', '1000'), ('0', '0')],
)
def test_ask_amount_accepts_spanish_and_english_formats(text: str, expected: str) -> None:
    assert ScriptedIO([text]).ask_amount('Cantidad') == Decimal(expected)


def test_ask_amount_rejects_negative_and_garbage() -> None:
    io = ScriptedIO(['-5', 'NaN', 'mucho', '10'])
    assert io.ask_amount('Cantidad') == Decimal('10')
    assert io.output.count('✗') == 3


def test_ask_text_and_choice() -> None:
    io = ScriptedIO(['   ', ' hola ', 'quizá', 'S'])
    assert io.ask_text('Texto') == 'hola'
    assert io.confirm('¿Seguro?') is True
    assert '[s/n]' in io.output


def test_user_text_is_not_parsed_as_markup() -> None:
    io = ScriptedIO(['[bold]x[/]', '5'])
    io.ask_int('Número')
    assert '«[bold]x[/]»' in io.output


def test_scripted_io_runs_out_of_answers() -> None:
    with pytest.raises(EOFError):
        ScriptedIO([]).ask('¿Algo?')


def test_rich_io_reads_from_the_console(monkeypatch: pytest.MonkeyPatch) -> None:
    io = RichIO()
    monkeypatch.setattr(io.console, 'input', lambda prompt: 'respuesta')
    assert io.ask('Pregunta [x]') == 'respuesta'
