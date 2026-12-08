import pytest
from vector import Vector3
from rayo import Rayo
from camara import Camara
from iluminacion import Luz
from objeto import Esfera, Plano
from escena import Escena
from render import (
    interseccion_mas_cercana,
    trazar_rayo,
    renderizar_fila,
    renderizar,
    guardar_ppm,
    _dividir_filas,
    _canal_a_byte,
    _validar_imagen,
)

FONDO = Vector3(0.1, 0.1, 0.2)


def hacer_escena(objetos, luces, ambiente=0.1, ancho=12, alto=8):
    """Escena pequeña con la camara mirando hacia -z desde z = 5."""
    camara = Camara(Vector3(0, 0, 5), Vector3(0, 0, 0), 60, ancho, alto)
    return Escena(ancho, alto, camara, FONDO, ambiente, luces, objetos)


def _tupla(color):
    return (color.x, color.y, color.z)


def test_cercana_sin_objetos():
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))
    assert interseccion_mas_cercana(rayo, []) == (None, None)


def test_cercana_un_objeto():
    esfera = Esfera(Vector3(0, 0, 5), 1)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    objeto, t = interseccion_mas_cercana(rayo, [esfera])
    assert objeto is esfera
    assert t == pytest.approx(4.0)


def test_cercana_elige_el_mas_cercano_sin_importar_el_orden():
    cerca = Esfera(Vector3(0, 0, 5), 1)
    lejos = Esfera(Vector3(0, 0, 10), 1)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert interseccion_mas_cercana(rayo, [cerca, lejos])[0] is cerca
    assert interseccion_mas_cercana(rayo, [lejos, cerca])[0] is cerca


def test_cercana_ningun_objeto_es_golpeado():
    esfera = Esfera(Vector3(0, 10, 5), 1)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert interseccion_mas_cercana(rayo, [esfera]) == (None, None)


def test_cercana_ignora_objetos_detras_del_rayo():
    detras = Esfera(Vector3(0, 0, -5), 1)
    delante = Esfera(Vector3(0, 0, 10), 1)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    assert interseccion_mas_cercana(rayo, [detras, delante])[0] is delante


def test_cercana_mezcla_esfera_y_plano():
    plano = Plano(Vector3(0, 0, 3), Vector3(0, 0, 1))
    esfera = Esfera(Vector3(0, 0, 8), 1)
    rayo = Rayo(Vector3(0, 0, 0), Vector3(0, 0, 1))

    objeto, t = interseccion_mas_cercana(rayo, [esfera, plano])
    assert objeto is plano
    assert t == pytest.approx(3.0)


def test_trazar_rayo_que_no_choca_devuelve_el_fondo():
    escena = hacer_escena([Esfera(Vector3(0, 10, 0), 1)], [])
    rayo = Rayo(Vector3(0, 0, 5), Vector3(0, 0, -1))

    assert trazar_rayo(rayo, escena) is FONDO


def test_trazar_rayo_esfera_iluminada_de_frente():
    esfera = Esfera(Vector3(0, 0, 0), 1, Vector3(1, 0.5, 0.25))
    luz = Luz(Vector3(0, 0, 10), 1.0)
    escena = hacer_escena([esfera], [luz], ambiente=0.1)
    rayo = Rayo(Vector3(0, 0, 5), Vector3(0, 0, -1))

    # factor = 0.1 + 1.0 = 1.1, luego se limita a 1
    assert _tupla(trazar_rayo(rayo, escena)) == pytest.approx((1.0, 0.55, 0.275))


def test_trazar_rayo_sin_luces_solo_ambiente():
    esfera = Esfera(Vector3(0, 0, 0), 1, Vector3(1, 0.5, 0.25))
    escena = hacer_escena([esfera], [], ambiente=0.2)
    rayo = Rayo(Vector3(0, 0, 5), Vector3(0, 0, -1))

    assert _tupla(trazar_rayo(rayo, escena)) == pytest.approx((0.2, 0.1, 0.05))


def test_trazar_rayo_con_sombra():
    suelo = Plano(Vector3(0, 0, 0), Vector3(0, 1, 0), Vector3(0.5, 0.5, 0.5))
    bloqueador = Esfera(Vector3(0, 3, 0), 1, Vector3(1, 1, 1))
    luz = Luz(Vector3(0, 10, 0), 1.0)
    rayo = Rayo(Vector3(0, 5, 5), Vector3(0, -1, -1))  # llega al suelo en (0, 0, 0)

    con_sombra = hacer_escena([suelo, bloqueador], [luz], ambiente=0.1)
    sin_sombra = hacer_escena([suelo], [luz], ambiente=0.1)

    assert _tupla(trazar_rayo(rayo, con_sombra)) == pytest.approx((0.05, 0.05, 0.05))
    assert _tupla(trazar_rayo(rayo, sin_sombra)) == pytest.approx((0.55, 0.55, 0.55))


def test_trazar_rayo_plano_visto_por_la_cara_de_atras_se_ilumina():
    # El rayo viene desde abajo del suelo, la luz tambien esta abajo.
    # Sin invertir la normal, el plano se veria negro.
    suelo = Plano(Vector3(0, 0, 0), Vector3(0, 1, 0), Vector3(0.5, 0.5, 0.5))
    luz = Luz(Vector3(0, -10, 0), 1.0)
    escena = hacer_escena([suelo], [luz], ambiente=0.1)
    rayo = Rayo(Vector3(0, -5, 5), Vector3(0, 1, -1))

    assert _tupla(trazar_rayo(rayo, escena)) == pytest.approx((0.55, 0.55, 0.55))


def test_trazar_rayo_plano_visto_por_atras_con_luz_del_otro_lado():
    # El rayo viene desde abajo pero la luz esta arriba: el lado visible no recibe luz.
    suelo = Plano(Vector3(0, 0, 0), Vector3(0, 1, 0), Vector3(0.5, 0.5, 0.5))
    luz = Luz(Vector3(0, 10, 0), 1.0)
    escena = hacer_escena([suelo], [luz], ambiente=0.1)
    rayo = Rayo(Vector3(0, -5, 5), Vector3(0, 1, -1))

    assert _tupla(trazar_rayo(rayo, escena)) == pytest.approx((0.05, 0.05, 0.05))


def test_renderizar_fila_tiene_un_pixel_por_columna():
    escena = hacer_escena([], [])
    fila = renderizar_fila(escena, 0)

    assert len(fila) == escena.ancho
    assert all(isinstance(p, Vector3) for p in fila)


def test_renderizar_dimensiones_alto_por_ancho():
    escena = hacer_escena([], [], ancho=12, alto=8)
    imagen = renderizar(escena)

    assert len(imagen) == 8
    assert all(len(fila) == 12 for fila in imagen)


def test_renderizar_escena_vacia_es_todo_fondo():
    escena = hacer_escena([], [])
    imagen = renderizar(escena)

    assert all(p is FONDO for fila in imagen for p in fila)


def test_renderizar_esfera_aparece_en_el_centro_y_no_en_las_esquinas():
    esfera = Esfera(Vector3(0, 0, 0), 1, Vector3(1, 0, 0))
    escena = hacer_escena([esfera], [Luz(Vector3(0, 0, 10))], ancho=21, alto=21)
    imagen = renderizar(escena)

    assert _tupla(imagen[10][10]) != _tupla(FONDO)   # centro: esfera
    assert imagen[0][0] is FONDO                     # esquina: fondo
    assert imagen[20][20] is FONDO


def test_renderizar_paralelo_igual_a_secuencial():
    esfera = Esfera(Vector3(0, 0, 0), 1, Vector3(1, 0, 0))
    suelo = Plano(Vector3(0, -1, 0), Vector3(0, 1, 0), Vector3(0.7, 0.7, 0.7))
    escena = hacer_escena([esfera, suelo], [Luz(Vector3(5, 8, 5), 0.9)], ancho=16, alto=12)

    secuencial = renderizar(escena, 1)
    paralelo = renderizar(escena, 3)

    assert len(paralelo) == len(secuencial)
    for fila_s, fila_p in zip(secuencial, paralelo):
        for ps, pp in zip(fila_s, fila_p):
            assert _tupla(pp) == pytest.approx(_tupla(ps))


def test_renderizar_mas_trabajadores_que_filas():
    escena = hacer_escena([], [], ancho=4, alto=2)
    imagen = renderizar(escena, 6)

    assert len(imagen) == 2


@pytest.mark.parametrize("trabajadores", [0, -1])
def test_renderizar_trabajadores_no_positivos(trabajadores):
    with pytest.raises(ValueError):
        renderizar(hacer_escena([], []), trabajadores)


@pytest.mark.parametrize("trabajadores", [2.0, "2", None, True])
def test_renderizar_trabajadores_no_enteros(trabajadores):
    with pytest.raises(TypeError):
        renderizar(hacer_escena([], []), trabajadores)



@pytest.mark.parametrize("alto,bloques", [(10, 3), (10, 10), (7, 2), (1, 1), (100, 8)])
def test_dividir_filas_cubre_todo_sin_huecos_ni_solapes(alto, bloques):
    rangos = _dividir_filas(alto, bloques)

    assert rangos[0][0] == 0
    assert rangos[-1][1] == alto
    for (_, fin), (inicio, _) in zip(rangos, rangos[1:]):
        assert fin == inicio


def test_dividir_filas_bloques_equilibrados():
    tamanos = [fin - inicio for inicio, fin in _dividir_filas(10, 3)]

    assert sorted(tamanos) == [3, 3, 4]
    assert max(tamanos) - min(tamanos) <= 1


def test_dividir_filas_mas_bloques_que_filas():
    assert _dividir_filas(3, 10) == [(0, 1), (1, 2), (2, 3)]


def test_dividir_filas_un_solo_bloque():
    assert _dividir_filas(5, 1) == [(0, 5)]


def test_dividir_filas_bloques_cero_se_trata_como_uno():
    assert _dividir_filas(5, 0) == [(0, 5)]



@pytest.mark.parametrize("valor,esperado", [
    (0.0, 0), (1.0, 255), (0.5, 128), (0.2, 51), (-0.5, 0), (3.0, 255),
])
def test_canal_a_byte(valor, esperado):
    assert _canal_a_byte(valor) == esperado



def test_validar_imagen_correcta():
    _validar_imagen([[Vector3(0, 0, 0), Vector3(1, 1, 1)]])  # no debe lanzar


def test_validar_imagen_no_es_lista():
    with pytest.raises(ValueError):
        _validar_imagen("imagen")


def test_validar_imagen_vacia():
    with pytest.raises(ValueError):
        _validar_imagen([])


def test_validar_imagen_fila_cero_no_es_lista():
    with pytest.raises(TypeError):
        _validar_imagen([5])


def test_validar_imagen_fila_vacia():
    with pytest.raises(ValueError):
        _validar_imagen([[]])


def test_validar_imagen_filas_de_distinto_ancho():
    negro = Vector3(0, 0, 0)
    with pytest.raises(ValueError):
        _validar_imagen([[negro, negro], [negro]])


def test_validar_imagen_fila_que_no_es_lista():
    negro = Vector3(0, 0, 0)
    with pytest.raises(TypeError):
        _validar_imagen([[negro], 5])


def test_validar_imagen_pixel_que_no_es_vector3():
    with pytest.raises(TypeError):
        _validar_imagen([[(1, 1, 1)]])




def test_guardar_ppm_contenido(tmp_path):
    imagen = [
        [Vector3(1, 0, 0), Vector3(0, 1, 0)],
        [Vector3(0, 0, 1), Vector3(1, 1, 1)],
    ]
    ruta = tmp_path / "salida.ppm"
    guardar_ppm(imagen, str(ruta))

    lineas = ruta.read_text(encoding="utf-8").splitlines()
    assert lineas == [
        "P3",
        "2 2",
        "255",
        "255 0 0 0 255 0",
        "0 0 255 255 255 255",
    ]


def test_guardar_ppm_ancho_y_alto_en_el_encabezado(tmp_path):
    imagen = [[Vector3(0, 0, 0)] * 5 for _ in range(3)]  # 5 de ancho, 3 de alto
    ruta = tmp_path / "salida.ppm"
    guardar_ppm(imagen, str(ruta))

    assert ruta.read_text(encoding="utf-8").splitlines()[1] == "5 3"


def test_guardar_ppm_limita_colores_fuera_de_rango(tmp_path):
    ruta = tmp_path / "salida.ppm"
    guardar_ppm([[Vector3(2.0, -1.0, 0.5)]], str(ruta))

    assert ruta.read_text(encoding="utf-8").splitlines()[3] == "255 0 128"


def test_guardar_ppm_imagen_invalida_no_crea_el_archivo(tmp_path):
    ruta = tmp_path / "salida.ppm"
    with pytest.raises(ValueError):
        guardar_ppm([], str(ruta))

    assert not ruta.exists()


def test_guardar_ppm_de_un_render_real(tmp_path):
    escena = hacer_escena([Esfera(Vector3(0, 0, 0), 1, Vector3(1, 0, 0))], [Luz(Vector3(0, 0, 10))])
    ruta = tmp_path / "render.ppm"
    guardar_ppm(renderizar(escena), str(ruta))

    lineas = ruta.read_text(encoding="utf-8").splitlines()
    assert lineas[0] == "P3"
    assert lineas[1] == f"{escena.ancho} {escena.alto}"
    assert len(lineas) == 3 + escena.alto
    assert all(len(l.split()) == 3 * escena.ancho for l in lineas[3:])

def test_trazar_rayo_reflexion_total_refleja_el_fondo():
    espejo = Plano(Vector3(0, 0, 0), Vector3(0, 0, 1), Vector3(1, 0, 0), reflexion=1.0)
    escena = hacer_escena([espejo], [], ambiente=0.5)
    rayo = Rayo(Vector3(0, 0, 5), Vector3(0, 0, -1))

    assert _tupla(trazar_rayo(rayo, escena)) == pytest.approx(_tupla(FONDO))


def test_trazar_rayo_reflexion_parcial_mezcla_colores():
    espejo = Plano(Vector3(0, 0, 0), Vector3(0, 0, 1), Vector3(1, 0, 0), reflexion=0.5)
    escena = hacer_escena([espejo], [], ambiente=0.5)
    rayo = Rayo(Vector3(0, 0, 5), Vector3(0, 0, -1))

    esperado = (0.5 * 0.5 + 0.5 * FONDO.x, 0.5 * FONDO.y, 0.5 * FONDO.z)
    assert _tupla(trazar_rayo(rayo, escena)) == pytest.approx(esperado)


def test_trazar_rayo_espejo_refleja_otro_objeto():
    espejo = Plano(Vector3(0, 0, 0), Vector3(0, 0, 1), Vector3(0, 0, 0), reflexion=1.0)
    esfera = Esfera(Vector3(0, 0, 6), 1, Vector3(0, 1, 0))
    escena = hacer_escena([espejo, esfera], [], ambiente=0.4)
    rayo = Rayo(Vector3(0, 0, 3), Vector3(0, 0, -1))

    assert _tupla(trazar_rayo(rayo, escena)) == pytest.approx((0.0, 0.4, 0.0))


def test_trazar_rayo_detiene_rebotes_en_cero():
    espejo_1 = Plano(Vector3(0, 0, 0), Vector3(0, 0, 1), Vector3(1, 0, 0), reflexion=1.0)
    espejo_2 = Plano(Vector3(0, 0, 4), Vector3(0, 0, -1), Vector3(0, 1, 0), reflexion=1.0)
    escena = hacer_escena([espejo_1, espejo_2], [], ambiente=0.2)
    rayo = Rayo(Vector3(0, 0, 2), Vector3(0, 0, -1))

    color = trazar_rayo(rayo, escena, rebotes=3)
    assert 0.0 <= color.x <= 1.0 and 0.0 <= color.y <= 1.0 and 0.0 <= color.z <= 1.0