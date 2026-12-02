"""Día 2 · Calculadora de comisiones (tipos numéricos y redondeo)."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

from rich.markup import escape
from rich.table import Table

from proyectos.io import IO

TITLE = 'Calculadora de comisiones'
CONCEPTS = 'tipos, conversiones, redondeo'

DEFAULT_RATE = Decimal('0.13')
CENT = Decimal('0.01')


def commission(sales: Decimal, rate: Decimal = DEFAULT_RATE) -> Decimal:
    """Commission rounded to cents with half-up rounding (as banks do)."""
    if sales < 0:
        raise ValueError('Sales cannot be negative')
    return (sales * rate).quantize(CENT, rounding=ROUND_HALF_UP)


def format_euros(amount: Decimal) -> str:
    """``1234.5`` → ``1.234,50 €``."""
    integer, cents = f'{amount.quantize(CENT):.2f}'.split('.')
    groups = f'{int(integer):,}'.replace(',', '.')
    return f'{groups},{cents} €'


def run(io: IO) -> None:
    name = io.ask_text('¿Cómo te llamas?')
    sales = io.ask_amount('¿Cuánto has vendido este mes? (€)')
    table = Table(title=f'Comisiones de {escape(name)}', show_header=False, title_style='bold')
    table.add_row('Ventas', format_euros(sales))
    table.add_row('Comisión', f'{DEFAULT_RATE * 100:.0f} %')
    table.add_row('[bold green]A cobrar[/]', f'[bold green]{format_euros(commission(sales))}[/]')
    io.say(table)
