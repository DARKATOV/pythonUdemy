"""Día 6 · Recetario (archivos, directorios y pathlib).

Each category is a folder and each recipe a text file, so the book can
be browsed and edited with any file manager too.
"""

from __future__ import annotations

import os
import re
import shutil
from importlib.resources import as_file, files
from pathlib import Path

from rich.markup import escape
from rich.panel import Panel
from rich.table import Table

from proyectos.io import IO

TITLE = 'Recetario'
CONCEPTS = 'pathlib, archivos, directorios'

EXTENSION = '.txt'
NAME = re.compile(r'^[\w][\w .,()&-]{0,59}$')


class CookbookError(Exception):
    """A user-facing problem: invalid name, missing or duplicated item."""


def to_filename(name: str) -> str:
    """``Tortilla de patatas`` → ``Tortilla_de_patatas``; rejects paths and odd characters."""
    cleaned = ' '.join(name.split())
    if not NAME.fullmatch(cleaned) or '..' in cleaned:
        raise CookbookError(f'«{name}» no es un nombre válido: usa letras, números y espacios (máx. 60).')
    return cleaned.replace(' ', '_')


def to_title(filename: str) -> str:
    return filename.removesuffix(EXTENSION).replace('_', ' ')


class Cookbook:
    def __init__(self, root: Path) -> None:
        self.root = root

    @classmethod
    def open(cls, root: Path) -> Cookbook:
        """Opens a cookbook, filling an empty folder with the sample recipes."""
        book = cls(root)
        if not root.exists() or not any(root.iterdir()):
            root.mkdir(parents=True, exist_ok=True)
            with as_file(files('proyectos') / 'recetas') as samples:
                shutil.copytree(samples, root, dirs_exist_ok=True)
        return book

    def _category(self, name: str) -> Path:
        path = self.root / to_filename(name)
        if not path.is_dir():
            raise CookbookError(f'No existe la categoría «{name}».')
        return path

    def _recipe(self, category: str, name: str) -> Path:
        path = self._category(category) / (to_filename(name) + EXTENSION)
        if not path.is_file():
            raise CookbookError(f'No existe la receta «{name}» en «{category}».')
        return path

    def categories(self) -> list[str]:
        return sorted(to_title(p.name) for p in self.root.iterdir() if p.is_dir())

    def recipes(self, category: str) -> list[str]:
        folder = self._category(category)
        return sorted(to_title(p.name) for p in folder.glob(f'*{EXTENSION}'))

    def count(self) -> int:
        return sum(1 for _ in self.root.glob(f'*/*{EXTENSION}'))

    def read(self, category: str, name: str) -> str:
        return self._recipe(category, name).read_text(encoding='utf-8')

    def create_recipe(self, category: str, name: str, content: str) -> Path:
        path = self._category(category) / (to_filename(name) + EXTENSION)
        if path.exists():
            raise CookbookError(f'Ya existe la receta «{name}».')
        path.write_text(content.strip() + os.linesep, encoding='utf-8')
        return path

    def delete_recipe(self, category: str, name: str) -> None:
        self._recipe(category, name).unlink()

    def create_category(self, name: str) -> Path:
        path = self.root / to_filename(name)
        if path.exists():
            raise CookbookError(f'Ya existe la categoría «{name}».')
        path.mkdir()
        return path

    def delete_category(self, name: str) -> int:
        """Deletes a category and its recipes; returns how many recipes were removed."""
        folder = self._category(name)
        removed = len(list(folder.glob(f'*{EXTENSION}')))
        shutil.rmtree(folder)
        return removed


def default_root() -> Path:
    return Path(os.environ.get('RECETARIO_DIR', Path.home() / 'Recetas'))


def choose(io: IO, title: str, options: list[str]) -> str | None:
    if not options:
        io.say('[dim]No hay nada aquí todavía.[/]')
        return None
    table = Table(title=title, show_header=False, title_style='bold')
    for number, option in enumerate(options, 1):
        table.add_row(f'[cyan]{number}[/]', escape(option))
    io.say(table)
    return options[io.ask_int('Número', minimum=1, maximum=len(options)) - 1]


MENU = (
    'Leer una receta',
    'Crear una receta',
    'Crear una categoría',
    'Borrar una receta',
    'Borrar una categoría',
    'Salir',
)


def run(io: IO, root: Path | None = None) -> None:
    book = Cookbook.open(root or default_root())
    home = str(Path.home())
    shown = str(book.root)
    shown = '~' + shown.removeprefix(home) if shown.startswith(home) else shown
    io.say(f'Recetas en [bold]{escape(shown)}[/]')
    while True:
        io.say(f'[bold]{book.count()}[/] recetas en [bold]{len(book.categories())}[/] categorías.')
        action = choose(io, 'Recetario', list(MENU))
        try:
            if action == 'Salir' or action is None:
                return
            if action == 'Crear una categoría':
                name = io.ask_text('Nombre de la categoría')
                book.create_category(name)
                io.say(f'[green]Categoría «{escape(name)}» creada.[/]')
                continue
            category = choose(io, 'Categorías', book.categories())
            if category is None:
                continue
            if action == 'Borrar una categoría':
                if io.confirm(f'¿Borrar «{category}» y todas sus recetas?'):
                    removed = book.delete_category(category)
                    io.say(f'[green]Categoría borrada ({removed} recetas).[/]')
            elif action == 'Crear una receta':
                name = io.ask_text('Nombre de la receta')
                content = io.ask_text('Ingredientes y pasos (usa « | » para separar líneas)')
                book.create_recipe(category, name, content.replace(' | ', '\n'))
                io.say(f'[green]Receta «{escape(name)}» guardada.[/]')
            else:
                recipe = choose(io, category, book.recipes(category))
                if recipe is None:
                    continue
                if action == 'Leer una receta':
                    text = escape(book.read(category, recipe))
                    io.say(Panel(text, title=escape(recipe), border_style='green'))
                elif io.confirm(f'¿Borrar «{recipe}»?'):
                    book.delete_recipe(category, recipe)
                    io.say('[green]Receta borrada.[/]')
        except CookbookError as error:
            io.error(str(error))
