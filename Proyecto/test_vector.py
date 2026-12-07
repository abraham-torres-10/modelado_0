import pytest
from vector import Vector3

def test_suma():
    v1 = Vector3(2, 3, 1)
    v2 = Vector3(1, 2, 5)
    resultado = v1 + v2

    assert resultado.x == 3
    assert resultado.y == 5
    assert resultado.z == 6

def test_resta():
    v1 = Vector3(5, 7, 2)
    v2 = Vector3(2, 3, 1)
    resultado = v1 - v2

    assert resultado.x == 3
    assert resultado.y == 4
    assert resultado.z == 1

def test_multiplicacion_escalar():
    v = Vector3(3, 4, 5) 
    resultado = v * 2

    assert resultado.x == 6
    assert resultado.y == 8
    assert resultado.z == 10

def test_multiplicacion_izquierda():
    v = Vector3(3, 4, 5)
    resultado = 2 * v

    assert resultado.x == 6
    assert resultado.y == 8
    assert resultado.z == 10

def test_multiplicacion_vectores():
    v1 = Vector3(2, 3, 4)
    v2 = Vector3(5, 6, 7)
    resultado = v1.mul_vectores(v2)

    assert resultado.x == 10
    assert resultado.y == 18
    assert resultado.z == 28

def test_division_escalar():
    v = Vector3(6, 8, 10)
    resultado = v / 2

    assert resultado.x == 3
    assert resultado.y == 4
    assert resultado.z == 5

def test_division_por_cero():
    v = Vector3(6, 8, 10)
    with pytest.raises(ZeroDivisionError):
        resultado = v / 0

def test_producto_punto():
    v1 = Vector3(2, 3, 1)
    v2 = Vector3(1, 2, 4)
    resultado = v1.dot(v2)

    assert resultado == 12

def test_producto_cruz():
    v1 = Vector3(2, 3, 1)
    v2 = Vector3(1, 2, 4)
    resultado = v1.cruz(v2)

    assert resultado.x == 10
    assert resultado.y == -7
    assert resultado.z == 1

def test_vector_opuesto():
    v = Vector3(2, 3, 4)
    resultado = -v

    assert resultado.x == -2
    assert resultado.y == -3
    assert resultado.z == -4

def test_norma():
    v = Vector3(3, 4, 0)
    resultado = v.norma()

    assert resultado == 5.0

def test_normalizacion():
    v = Vector3(3, 4, 0)
    resultado = v.normalized()

    assert resultado.x == pytest.approx(0.6)
    assert resultado.y == pytest.approx(0.8)
    assert resultado.z == pytest.approx(0.0)

def test_normalizacion_vector_cero():
    v = Vector3(0, 0, 0)
    with pytest.raises(ValueError):
        resultado = v.normalized()
