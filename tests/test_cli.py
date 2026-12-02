from pathlib import Path

import pytest

from proyectos import __version__, cli
from proyectos.io import ScriptedIO


def test_menu_runs_a_project_and_exits(tmp_path: Path) -> None:
    io = ScriptedIO(['7', '1', 'Vigo', 'azul', '0'])
    assert cli.main([], io) == 0
    assert 'Nombre de tu cerveza' in io.output
    assert 'Vigo Azul' in io.output
    assert 'Elige un número entre 0 y 6.' in io.output
    assert '¡Hasta pronto!' in io.output


def test_project_can_be_opened_directly(tmp_path: Path) -> None:
    io = ScriptedIO(['6'])
    cli.main(['recetario', '--recetario', str(tmp_path / 'r')], io)
    assert '4 recetas en 4 categorías' in io.output


def test_menu_opens_the_recipe_book(tmp_path: Path) -> None:
    io = ScriptedIO(['6', '6', '0'])
    cli.main(['--recetario', str(tmp_path / 'r')], io)
    assert 'Día 6 · Recetario' in io.output


def test_end_of_input_exits_cleanly() -> None:
    io = ScriptedIO([])
    assert cli.main([], io) == 0
    assert '¡Hasta pronto!' in io.output


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        cli.main(['--version'])
    assert __version__ in capsys.readouterr().out


def test_unknown_project_is_rejected() -> None:
    with pytest.raises(SystemExit):
        cli.main(['tetris'])
