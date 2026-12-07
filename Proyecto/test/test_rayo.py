import pytest
from vector import Vector3
from rayo import Rayo


def test_creacion_rayo():
    origen = Vector3(1, 2, 3)
    direccion = Vector3(0, 0, 1)
    rayo = Rayo(origen, direccion)

    assert rayo.origen.x == 1
    assert rayo.origen.y == 2
    assert rayo.origen.z == 3
    assert rayo.direccion.x == 0
    assert rayo.direccion.y == 0
    assert rayo.direccion.z == 1


def test_point_at_t_cero():
    rayo = Rayo(Vector3(1, 2, 3), Vector3(0, 0, 1))
    punto = rayo.point_at(0)

    assert punto.x == 1
    assert punto.y == 2
    assert punto.z == 3


def test_point_at_t_positivo():
    rayo = Rayo(Vector3(1, 2, 3), Vector3(1, 0, 2))
    punto = rayo.point_at(2)

    assert punto.x == pytest.approx(1 + 2 / 5 ** 0.5)
    assert punto.y == 2
    assert punto.z == pytest.approx(3 + 4 / 5 ** 0.5)


def test_point_at_t_negativo():
    rayo = Rayo(Vector3(0, 0, 0), Vector3(1, 1, 1))
    punto = rayo.point_at(-1)

    assert punto.x == pytest.approx(-1 / 3 ** 0.5)
    assert punto.y == pytest.approx(-1 / 3 ** 0.5)
    assert punto.z == pytest.approx(-1 / 3 ** 0.5)


def test_point_at_no_modifica_el_rayo():
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))
    rayo.point_at(5)

    assert rayo.origen.z == 0
    assert rayo.direccion.z == 1