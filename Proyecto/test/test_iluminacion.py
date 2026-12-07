import math
import pytest
from vector import Vector3 
from iluminacion import Luz, calcular_difuso, calcular_iluminacion, en_sombra
from objeto import Plano, Esfera

PUNTO = Vector3(0, 0, 0)
NORMAL = Vector3(0, 0, -1)
COLOR = Vector3(0.8, 0.4, 0.2)


def test_luz_atributos():
    luz = Luz(Vector3(1, 2, 3), 0.5)
    assert luz.posicion.x == 1
    assert luz.posicion.y == 2
    assert luz.posicion.z == 3
    assert luz.intensidad == 0.5


def test_difuso_luz_de_frente():
    luz = Luz(Vector3(0, 0, -5))
    assert calcular_difuso(PUNTO, NORMAL, luz) == pytest.approx(1.0)


def test_difuso_luz_perpendicular():
    luz = Luz(Vector3(5, 0, 0))
    assert calcular_difuso(PUNTO, NORMAL, luz) == pytest.approx(0)


def test_difuso_luz_por_detras():
    luz = Luz(Vector3(0, 0, 5))
    assert calcular_difuso(PUNTO, NORMAL, luz) == pytest.approx(0.0)


def test_difuso_45_grados():
    luz = Luz(Vector3(1, 0, -1))
    assert calcular_difuso(PUNTO, NORMAL, luz) == pytest.approx(math.sqrt(0.5))


def test_difuso_con_intensidad():
    luz = Luz(Vector3(0, 0, -5), 0.5)
    assert calcular_difuso(PUNTO, NORMAL, luz) == pytest.approx(0.5)


def test_difuso_no_limita_el_factor():
    luz = Luz(Vector3(0, 0, -5), 3.0)
    assert calcular_difuso(PUNTO, NORMAL, luz) == pytest.approx(3.0)


def test_iluminacion_ambiental_sin_luces():
    color = calcular_iluminacion(PUNTO, NORMAL, COLOR, 0.25, [], [])
    assert (color.x, color.y, color.z) == pytest.approx((0.2, 0.1, 0.05))


def test_iluminacion_ambiental_y_difusa():
    luz = Luz(Vector3(0, 0, -5), 0.5)
    color = calcular_iluminacion(PUNTO, NORMAL, COLOR, 0.1, [luz], [])
    assert (color.x, color.y, color.z) == pytest.approx((0.48, 0.24, 0.12))


def test_iluminacion_limita_canales_a_uno():
    luz = Luz(Vector3(0, 0, -5), 3.0)
    color = calcular_iluminacion(PUNTO, NORMAL, Vector3(1, 0.5, 0.2), 0.1, [luz], [])
    assert (color.x, color.y, color.z) == pytest.approx((1.0, 1.0, 0.62))


def test_punto_con_bloqueador_esta_en_sombra():
    suelo = Plano(Vector3(0, 0, 0), Vector3(0, 0, -1))
    bloqueador = Esfera(Vector3(0, 0, -3), 0.5)
    luz = Luz(Vector3(0, 0, -5))
    assert en_sombra(PUNTO, NORMAL, luz, [suelo, bloqueador])


def test_objeto_detras_de_la_luz_no_proyecta_sombra():
    bloqueador = Esfera(Vector3(0, 0, -7), 0.5)
    luz = Luz(Vector3(0, 0, -5))
    assert not en_sombra(PUNTO, NORMAL, luz, [bloqueador])


def test_luz_no_puede_tener_intensidad_negativa():
    with pytest.raises(ValueError):
        Luz(Vector3(0, 0, 0), -1)