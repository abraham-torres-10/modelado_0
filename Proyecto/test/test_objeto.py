import pytest
from vector import Vector3
from rayo import Rayo
from objeto import Objeto, Esfera, Plano, Triangulo, Cubo, Cilindro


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

# pruebitas de reflexion

def test_objeto_reflexion_valida():
    obj_defecto = Objeto((255, 0, 0))
    obj_espejo = Objeto((255, 0, 0), reflexion=0.5)

    assert obj_defecto.reflexion == 0.0
    assert obj_espejo.reflexion == pytest.approx(0.5)


def test_objeto_reflexion_invalida():
    with pytest.raises(ValueError):
        Objeto((255, 0, 0), reflexion=-0.1)
    with pytest.raises(ValueError):
        Objeto((255, 0, 0), reflexion=1.1)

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


# pruebitas para triangulos

def test_triangulo_interseccion_frontal():
    triangulo = Triangulo(Vector3(-1, -1, 5), Vector3(1, -1, 5), Vector3(0, 1, 5))
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert triangulo.interseccion(rayo) == pytest.approx(5.0)


def test_triangulo_sin_interseccion():
    triangulo = Triangulo(Vector3(-1, -1, 5), Vector3(1, -1, 5), Vector3(0, 1, 5))
    rayo = Rayo(Vector3(3, 3, 0), Vector3(0, 0, 1))

    assert triangulo.interseccion(rayo) is None


def test_triangulo_rayo_paralelo():
    triangulo = Triangulo(Vector3(-1, -1, 5), Vector3(1, -1, 5), Vector3(0, 1, 5))
    rayo = Rayo(Vector3(0, 0, 0), Vector3(1, 0, 0))

    assert triangulo.interseccion(rayo) is None


def test_triangulo_detras_del_origen():
    triangulo = Triangulo(Vector3(-1, -1, -5), Vector3(1, -1, -5), Vector3(0, 1, -5))
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert triangulo.interseccion(rayo) is None


def test_triangulo_normal_unitaria():
    triangulo = Triangulo(Vector3(0, 0, 5), Vector3(2, 0, 5), Vector3(0, 2, 5))
    normal = triangulo.normal_en(Vector3(0.5, 0.5, 5))

    assert normal.norma() == pytest.approx(1.0)
    assert abs(normal.z) == pytest.approx(1.0)


def test_triangulo_vertices_colineales():
    with pytest.raises(ValueError):
        Triangulo(Vector3(0, 0, 0), Vector3(1, 1, 1), Vector3(2, 2, 2))


# pruebitas para cubos

def test_cubo_interseccion_frontal():
    cubo = Cubo(Vector3(0, 0, 5), 2)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert cubo.interseccion(rayo) == pytest.approx(4.0)


def test_cubo_sin_interseccion():
    cubo = Cubo(Vector3(0, 5, 5), 2)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert cubo.interseccion(rayo) is None


def test_cubo_detras_del_origen():
    cubo = Cubo(Vector3(0, 0, -5), 2)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert cubo.interseccion(rayo) is None


def test_cubo_origen_dentro():
    cubo = Cubo(Vector3(0, 0, 0), 2)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert cubo.interseccion(rayo) == pytest.approx(1.0)


def test_cubo_normal_en_caras():
    cubo = Cubo(Vector3(0, 0, 0), 2)

    n_derecha = cubo.normal_en(Vector3(1, 0.2, -0.3))
    n_abajo = cubo.normal_en(Vector3(0.1, -1, 0.4))
    n_frente = cubo.normal_en(Vector3(-0.2, 0.3, -1))

    assert (n_derecha.x, n_derecha.y, n_derecha.z) == pytest.approx((1.0, 0.0, 0.0))
    assert (n_abajo.x, n_abajo.y, n_abajo.z) == pytest.approx((0.0, -1.0, 0.0))
    assert (n_frente.x, n_frente.y, n_frente.z) == pytest.approx((0.0, 0.0, -1.0))


def test_cubo_lado_invalido():
    with pytest.raises(ValueError):
        Cubo(Vector3(0, 0, 0), 0)
    with pytest.raises(ValueError):
        Cubo(Vector3(0, 0, 0), -2)


# pruebitas para cilindros

def test_cilindro_interseccion_pared_lateral():
    cilindro = Cilindro(Vector3(0, 0, 5), 1, 4)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert cilindro.interseccion(rayo) == pytest.approx(4.0)


def test_cilindro_interseccion_tapa_superior():
    cilindro = Cilindro(Vector3(0, 0, 0), 2, 2)
    rayo = Rayo(Vector3(0, 5, 0), Vector3(0, -1, 0))

    assert cilindro.interseccion(rayo) == pytest.approx(4.0)


def test_cilindro_sin_interseccion_por_altura():
    cilindro = Cilindro(Vector3(0, 0, 5), 1, 2)
    rayo = Rayo(Vector3(0, 3, 0), Vector3(0, 0, 1))

    assert cilindro.interseccion(rayo) is None


def test_cilindro_detras_del_origen():
    cilindro = Cilindro(Vector3(0, 0, -5), 1, 2)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert cilindro.interseccion(rayo) is None


def test_cilindro_normal_lateral_y_tapas():
    cilindro = Cilindro(Vector3(0, 0, 0), 1, 2)

    n_lateral = cilindro.normal_en(Vector3(1, 0, 0))
    n_superior = cilindro.normal_en(Vector3(0.2, 1, 0.3))
    n_inferior = cilindro.normal_en(Vector3(0.2, -1, 0.3))

    assert (n_lateral.x, n_lateral.y, n_lateral.z) == pytest.approx((1.0, 0.0, 0.0))
    assert (n_superior.x, n_superior.y, n_superior.z) == pytest.approx((0.0, 1.0, 0.0))
    assert (n_inferior.x, n_inferior.y, n_inferior.z) == pytest.approx((0.0, -1.0, 0.0))


def test_cilindro_dimensiones_invalidas():
    with pytest.raises(ValueError):
        Cilindro(Vector3(0, 0, 0), 0, 2)
    with pytest.raises(ValueError):
        Cilindro(Vector3(0, 0, 0), 1, -1)