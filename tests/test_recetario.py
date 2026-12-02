from pathlib import Path

import pytest

from proyectos import recetario
from proyectos.io import ScriptedIO
from proyectos.recetario import Cookbook, CookbookError, to_filename


@pytest.fixture
def book(tmp_path: Path) -> Cookbook:
    return Cookbook.open(tmp_path / 'recetas')


def test_empty_folder_gets_the_samples(book: Cookbook) -> None:
    assert book.categories() == ['Carnes', 'Pescados y mariscos', 'Postres', 'Sopas']
    assert book.recipes('Postres') == ['Tarta de Santiago']
    assert 'almendra' in book.read('Postres', 'Tarta de Santiago')
    assert book.count() == 4


def test_existing_books_are_not_touched(tmp_path: Path) -> None:
    (tmp_path / 'Mías').mkdir()
    assert Cookbook.open(tmp_path).categories() == ['Mías']


def test_create_and_delete(book: Cookbook) -> None:
    book.create_category('Arroces')
    path = book.create_recipe('Arroces', 'Arroz con  bogavante', 'Arroz\nBogavante\n')
    assert path.name == 'Arroz_con_bogavante.txt'
    assert book.recipes('Arroces') == ['Arroz con bogavante']
    assert book.read('Arroces', 'Arroz con bogavante') == 'Arroz\nBogavante\n'
    book.delete_recipe('Arroces', 'Arroz con bogavante')
    assert book.recipes('Arroces') == []
    assert book.delete_category('Arroces') == 0
    assert 'Arroces' not in book.categories()


def test_duplicates_and_missing_items_raise(book: Cookbook) -> None:
    with pytest.raises(CookbookError, match='Ya existe la categoría'):
        book.create_category('Postres')
    with pytest.raises(CookbookError, match='Ya existe la receta'):
        book.create_recipe('Postres', 'Tarta de Santiago', 'x')
    with pytest.raises(CookbookError, match='No existe la categoría'):
        book.recipes('Verduras')
    with pytest.raises(CookbookError, match='No existe la receta'):
        book.read('Postres', 'Filloas')


@pytest.mark.parametrize('name', ['../etc', 'a/b', 'a\\b', '.oculta', '', 'x' * 61, 'ruta..mala'])
def test_unsafe_names_are_rejected(name: str) -> None:
    with pytest.raises(CookbookError):
        to_filename(name)


def test_run_reads_creates_and_deletes(tmp_path: Path) -> None:
    root = tmp_path / 'recetas'
    answers = [
        '1',
        '4',
        '1',  # leer: Sopas → Caldo gallego
        '3',
        'Arroces',  # crear categoría
        '2',
        '1',
        'Arroz negro',
        'Arroz | Tinta',  # crear receta en Arroces
        '2',
        '1',
        'Arroz negro',
        'Repetida',  # duplicada → error
        '4',
        '1',
        '1',
        's',  # borrar receta
        '5',
        '1',
        's',  # borrar categoría Arroces
        '1',
        '9',
        '1',
        '1',  # número fuera de rango, luego Carnes → Lacón
        '6',
    ]
    io = ScriptedIO(answers)
    recetario.run(io, root)
    out = io.output
    assert 'alubias blancas' in out
    assert 'Categoría «Arroces» creada.' in out
    assert 'Receta «Arroz negro» guardada.' in out
    assert 'Ya existe la receta «Arroz negro».' in out
    assert 'Receta borrada.' in out
    assert 'Categoría borrada (0 recetas).' in out
    assert 'Elige un número entre 1 y 4.' in out
    assert 'Lacón' in out
    assert not (root / 'Arroces').exists()


def test_run_with_empty_category(tmp_path: Path) -> None:
    root = tmp_path / 'recetas'
    Cookbook.open(root).create_category('Vacía')
    io = ScriptedIO(['1', '5', '6'])
    recetario.run(io, root)
    assert 'No hay nada aquí todavía.' in io.output


def test_default_root_uses_the_environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv('RECETARIO_DIR', str(tmp_path))
    assert recetario.default_root() == tmp_path
