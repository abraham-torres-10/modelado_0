import pytest
from vector import Vector3
from camara import Camara


def test_rayo_central_apunta_al_frente():
    camara = Camara(Vector3(0, 0, 5), Vector3(0, 0, 0), 90, 101, 101)
    rayo = camara.generar_rayo(50, 50)
    assert rayo.direccion.x == pytest.approx(0.0)
    assert rayo.direccion.y == pytest.approx(0.0)
    assert rayo.direccion.z == pytest.approx(-1.0)


def test_derecha_e_izquierda():
    camara = Camara(Vector3(0, 0, 5), Vector3(0, 0, 0), 90, 100, 100)
    assert camara.generar_rayo(99, 50).direccion.x > 0
    assert camara.generar_rayo(0, 50).direccion.x < 0


def test_la_fila_cero_es_la_de_arriba():
    camara = Camara(Vector3(0, 0, 5), Vector3(0, 0, 0), 90, 100, 100)
    assert camara.generar_rayo(50, 0).direccion.y > 0
    assert camara.generar_rayo(50, 99).direccion.y < 0


def test_rayo_con_direccion_unitaria_y_origen_en_la_camara():
    camara = Camara(Vector3(1, 2, 3), Vector3(0, 0, 0), 60, 40, 30)
    rayo = camara.generar_rayo(10, 10)
    assert rayo.direccion.norma() == pytest.approx(1.0)
    assert rayo.origen.x == 1 and rayo.origen.y == 2 and rayo.origen.z == 3


def test_ejes_perpendiculares():
    camara = Camara(Vector3(3, 4, 5), Vector3(0, 1, 0), 60, 40, 30)
    assert camara.direccion.dot(camara.derecha) == pytest.approx(0.0, abs=1e-9)
    assert camara.direccion.dot(camara.arriba) == pytest.approx(0.0, abs=1e-9)
    assert camara.derecha.dot(camara.arriba) == pytest.approx(0.0, abs=1e-9)


def test_camara_mirando_hacia_abajo():
    camara = Camara(Vector3(0, 5, 0), Vector3(0, 0, 0), 60, 10, 10)
    rayo = camara.generar_rayo(5, 5)
    assert rayo.direccion.norma() == pytest.approx(1.0)
    assert rayo.direccion.y < 0


def test_fov_invalido():
    with pytest.raises(ValueError):
        Camara(Vector3(0, 0, 5), Vector3(0, 0, 0), 180, 10, 10)
    with pytest.raises(ValueError):
        Camara(Vector3(0, 0, 5), Vector3(0, 0, 0), 0, 10, 10)


def test_dimensiones_invalidas():
    with pytest.raises(ValueError):
        Camara(Vector3(0, 0, 5), Vector3(0, 0, 0), 60, 0, 10)


def test_camara_mirando_a_su_posicion():
    with pytest.raises(ValueError):
        Camara(Vector3(1, 1, 1), Vector3(1, 1, 1), 60, 10, 10)


def test_pixel_fuera_de_la_imagen():
    camara = Camara(Vector3(0, 0, 5), Vector3(0, 0, 0), 60, 10, 10)
    with pytest.raises(ValueError):
        camara.generar_rayo(10, 0)


def test_dimensiones_deben_ser_enteras():
    with pytest.raises(TypeError):
        Camara(Vector3(0, 0, 5), Vector3(0, 0, 0), 60, 10.5, 10)
    with pytest.raises(TypeError):
        Camara(Vector3(0, 0, 5), Vector3(0, 0, 0), 60, 10, "10")
    with pytest.raises(TypeError):
        Camara(Vector3(0, 0, 5), Vector3(0, 0, 0), 60, True, 10)


def test_coordenadas_del_pixel_deben_ser_enteras():
    camara = Camara(Vector3(0, 0, 5), Vector3(0, 0, 0), 60, 10, 10)
    with pytest.raises(TypeError):
        camara.generar_rayo(2.5, 3)
    with pytest.raises(TypeError):
        camara.generar_rayo(2, "3")


def test_posicion_y_mira_a_deben_ser_vector3():
    with pytest.raises(TypeError):
        Camara((0, 0, 5), Vector3(0, 0, 0), 60, 10, 10)
    with pytest.raises(TypeError):
        Camara(Vector3(0, 0, 5), [0, 0, 0], 60, 10, 10)