import pytest
from vector import Vector3
from rayo import Rayo
from objeto import Objeto, Esfera, Plano


# pruebitas de la "clase base"

def test_objeto_guarda_color():
    obj = Objeto((255, 0, 0))
    assert obj.color == (255, 0, 0)


def test_objeto_interseccion_no_implementada():
    obj = Objeto(None)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))
    with pytest.raises(NotImplementedError):
        obj.interseccion(rayo)


def test_objeto_normal_no_implementada():
    obj = Objeto(None)
    with pytest.raises(NotImplementedError):
        obj.normal_en(Vector3(0, 0, 0))


# pruebitas de esferas

def test_esfera_atributos():
    esfera = Esfera(Vector3(1, 2, 3), 4, (0, 255, 0))

    assert esfera.centro.x == 1
    assert esfera.centro.y == 2
    assert esfera.centro.z == 3
    assert esfera.radio == 4
    assert esfera.color == (0, 255, 0)


def test_esfera_interseccion_frontal():
    esfera = Esfera(Vector3(0, 0, 5), 1)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert esfera.interseccion(rayo) == pytest.approx(4.0)


def test_esfera_interseccion_tangente():
    esfera = Esfera(Vector3(0, 1, 5), 1)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert esfera.interseccion(rayo) == pytest.approx(5.0)


def test_esfera_sin_interseccion():
    esfera = Esfera(Vector3(0, 5, 5), 1)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert esfera.interseccion(rayo) is None


def test_esfera_detras_del_origen():
    esfera = Esfera(Vector3(0, 0, -5), 1)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert esfera.interseccion(rayo) is None


def test_esfera_origen_dentro():
    esfera = Esfera(Vector3(0, 0, 0), 1)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert esfera.interseccion(rayo) == pytest.approx(1.0)


def test_esfera_direccion_no_unitaria():
    esfera = Esfera(Vector3(0, 0, 5), 1)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 2))

    # El punto de impacto debe estar en z = 4
    t = esfera.interseccion(rayo)
    assert t == pytest.approx(4.0)
    assert rayo.point_at(t).z == pytest.approx(4.0)


def test_esfera_devuelve_la_interseccion_mas_cercana():
    esfera = Esfera(Vector3(0, 0, 5), 1)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    t = esfera.interseccion(rayo)
    # t1 = 4 (entrada) y t2 = 6 (salida): debe regresar la de entrada
    assert t == pytest.approx(4.0)


def test_esfera_normal():
    esfera = Esfera(Vector3(0, 0, 5), 1)
    normal = esfera.normal_en(Vector3(0, 0, 4))

    assert normal.x == pytest.approx(0.0)
    assert normal.y == pytest.approx(0.0)
    assert normal.z == pytest.approx(-1.0)


def test_esfera_normal_es_unitaria():
    esfera = Esfera(Vector3(1, 1, 1), 2)
    normal = esfera.normal_en(Vector3(3, 1, 1))

    assert normal.norma() == pytest.approx(1.0)
    assert normal.x == pytest.approx(1.0)


# pruebitas para planos

def test_plano_atributos():
    plano = Plano(Vector3(0, 0, 5), Vector3(0, 0, 1), (0, 0, 255))

    assert plano.punto.z == 5
    assert plano.normal.z == pytest.approx(1.0)
    assert plano.color == (0, 0, 255)


def test_plano_normaliza_la_normal():
    plano = Plano(Vector3(0, 0, 0), Vector3(0, 0, 10))

    assert plano.normal.norma() == pytest.approx(1.0)
    assert plano.normal.z == pytest.approx(1.0)


def test_plano_interseccion_frontal():
    plano = Plano(Vector3(0, 0, 5), Vector3(0, 0, 1))
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert plano.interseccion(rayo) == pytest.approx(5.0)


def test_plano_interseccion_oblicua():
    plano = Plano(Vector3(0, 0, 5), Vector3(0, 0, 1))
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 1, 1))

    # La direccion se normliza, por lo que la distnancia hasta z = 5 es 5 * sqrt(2)
    t = plano.interseccion(rayo)
    assert t == pytest.approx(5.0 * 2 ** 0.5)
    assert rayo.point_at(t).z == pytest.approx(5.0)


def test_plano_rayo_paralelo():
    plano = Plano(Vector3(0, 0, 5), Vector3(0, 0, 1))
    rayo = Rayo(Vector3(0, 0, 0), Vector3(1, 0, 0))

    assert plano.interseccion(rayo) is None


def test_plano_interseccion_detras_del_origen():
    plano = Plano(Vector3(0, 0, -5), Vector3(0, 0, 1))
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert plano.interseccion(rayo) is None


def test_plano_rayo_desde_el_otro_lado():
    # Normal apuntando hacia -z, rayo yendo hacia +z: igual debe intersectar
    plano = Plano(Vector3(0, 0, 5), Vector3(0, 0, -1))
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert plano.interseccion(rayo) == pytest.approx(5.0)


def test_plano_normal_en():
    plano = Plano(Vector3(0, 0, 0), Vector3(0, 2, 0))
    normal = plano.normal_en(Vector3(7, 0, 3))

    assert normal.x == pytest.approx(0.0)
    assert normal.y == pytest.approx(1.0)
    assert normal.z == pytest.approx(0.0)