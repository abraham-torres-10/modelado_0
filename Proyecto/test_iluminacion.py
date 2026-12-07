import pytest
from vector import Vector3
from iluminacion import Luz, calcular_difuso

PUNTO = Vector3(0, 0, 0)
NORMAL = Vector3(0, 0, -1)
COLOR = (200, 100, 50)


def test_luz_atributos():
    luz = Luz(Vector3(1, 2, 3), 0.5)

    assert luz.posicion.x == 1
    assert luz.posicion.y == 2
    assert luz.posicion.z == 3
    assert luz.intensidad == 0.5


def test_difuso_luz_de_frente():
    luz = Luz(Vector3(0, 0, -5))
    assert calcular_difuso(PUNTO, NORMAL, luz, COLOR) == pytest.approx((200, 100, 50))


def test_difuso_luz_perpendicular():
    luz = Luz(Vector3(5, 0, 0))
    assert calcular_difuso(PUNTO, NORMAL, luz, COLOR) == pytest.approx((0, 0, 0))


def test_difuso_luz_por_detras():
    luz = Luz(Vector3(0, 0, 5))
    assert calcular_difuso(PUNTO, NORMAL, luz, COLOR) == pytest.approx((0, 0, 0))


def test_difuso_45_grados():
    luz = Luz(Vector3(1, 0, -1))
    r, g, b = calcular_difuso(PUNTO, NORMAL, luz, (100, 100, 100))

    assert r == pytest.approx(70.71, abs=0.01)


def test_difuso_con_intensidad():
    luz = Luz(Vector3(0, 0, -5), 0.5)
    assert calcular_difuso(PUNTO, NORMAL, luz, COLOR) == pytest.approx((100, 50, 25))


def test_difuso_no_pasa_de_255():
    luz = Luz(Vector3(0, 0, -5), 3.0)
    assert calcular_difuso(PUNTO, NORMAL, luz, COLOR) == pytest.approx((255, 255, 150))