from decimal import Decimal

import pytest

from proyectos import cerveza, comisiones
from proyectos.io import ScriptedIO


@pytest.mark.parametrize(
    ('city', 'color', 'expected'),
    [('lisboa', 'ÁMBAR', 'Lisboa Ámbar'), ('  nueva   york ', 'rojo', 'Nueva York Rojo')],
)
def test_beer_name(city: str, color: str, expected: str) -> None:
    assert cerveza.beer_name(city, color) == expected


def test_beer_run() -> None:
    io = ScriptedIO(['Vigo', 'azul'])
    cerveza.run(io)
    assert '🍺 Vigo Azul' in io.output


@pytest.mark.parametrize(
    ('sales', 'expected'),
    [('1000', '130.00'), ('12345.67', '1604.94'), ('0.5', '0.07'), ('0', '0.00')],
)
def test_commission_rounds_half_up_to_cents(sales: str, expected: str) -> None:
    assert comisiones.commission(Decimal(sales)) == Decimal(expected)


def test_commission_rejects_negative_sales() -> None:
    with pytest.raises(ValueError, match='negative'):
        comisiones.commission(Decimal(-1))


@pytest.mark.parametrize(
    ('amount', 'expected'),
    [('0', '0,00 €'), ('1234.5', '1.234,50 €'), ('1234567.891', '1.234.567,89 €')],
)
def test_format_euros(amount: str, expected: str) -> None:
    assert comisiones.format_euros(Decimal(amount)) == expected


def test_commission_run() -> None:
    io = ScriptedIO(['Ato', '12.345,67'])
    comisiones.run(io)
    assert '1.604,94 €' in io.output
    assert 'Comisiones de Ato' in io.output
