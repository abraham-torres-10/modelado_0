import os
import tempfile
import pytest
from escena import Escena, ErrorEscena
from objeto import Esfera, Plano, Triangulo, Cubo, Cilindro

RAIZ = os.path.join(os.path.dirname(__file__), "..")
ESCENA_SIMPLE = os.path.join(RAIZ, "escenas", "escena_simple.json")
ESCENA_COMPLEJA = os.path.join(RAIZ, "escenas", "escena_compleja.json")


def escena_base():
    return {
        "imagen": {"ancho": 4, "alto": 2},
        "camara": {"posicion": [0, 0, 5], "mira_a": [0, 0, 0], "fov": 60},
        "fondo": [0, 0, 0],
        "luz_ambiental": 0.1,
        "luces": [{"posicion": [0, 0, 10], "intensidad": 0.5}],
        "objetos": [{"tipo": "esfera", "centro": [0, 0, 0], "radio": 1, "color": [1, 1, 1]}],
    }


def test_carga_escena_simple():
    escena = Escena.cargar_desde_archivo(ESCENA_SIMPLE)

    assert (escena.ancho, escena.alto) == (200, 113)
    assert isinstance(escena.objetos[0], Esfera)
    assert len(escena.luces) == 1


def test_carga_escena_compleja():
    escena = Escena.cargar_desde_archivo(ESCENA_COMPLEJA)

    assert len(escena.objetos) == 6
    assert isinstance(escena.objetos[0], Plano)
    assert len(escena.luces) == 2


def test_errores_controlados():
    casos = {
        "falta camara": lambda d: d.pop("camara"),
        "fov invalido": lambda d: d["camara"].update(fov=180),
        "color fuera de rango": lambda d: d.update(fondo=[0, 2, 0]),
        "vector con 2 numeros": lambda d: d["camara"].update(posicion=[0, 1]),
        "radio negativo": lambda d: d["objetos"][0].update(radio=-1),
        "tipo desconocido": lambda d: d["objetos"][0].update(tipo="cono"),
        "ancho cero": lambda d: d["imagen"].update(ancho=0),
        "luz negativa": lambda d: d["luces"][0].update(intensidad=-1),
        "imagen no es objeto": lambda d: d.update(imagen=3),
        "camara mira a su posicion": lambda d: d["camara"].update(mira_a=[0, 0, 5]),
    }
    for nombre, estropear in casos.items():
        datos = escena_base()
        estropear(datos)
        with pytest.raises(ErrorEscena):
            Escena.desde_diccionario(datos)


def test_archivo_inexistente():
    with pytest.raises(ErrorEscena):
        Escena.cargar_desde_archivo("no_existe.json")


def test_json_mal_formado():
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = os.path.join(carpeta, "mala.json")
        with open(ruta, "w") as archivo:
            archivo.write("{ esto no es json")
        with pytest.raises(ErrorEscena):
            Escena.cargar_desde_archivo(ruta)


def test_numeros_no_finitos_son_error_controlado():
    nan = float("nan")
    inf = float("inf")
    casos = {
        "radio NaN": lambda d: d["objetos"][0].update(radio=nan),
        "radio infinito": lambda d: d["objetos"][0].update(radio=inf),
        "ancho infinito": lambda d: d["imagen"].update(ancho=inf),
        "ancho NaN": lambda d: d["imagen"].update(alto=nan),
        "intensidad infinita": lambda d: d["luces"][0].update(intensidad=inf),
        "fov NaN": lambda d: d["camara"].update(fov=nan),
        "posicion infinita": lambda d: d["camara"].update(posicion=[0, inf, 5]),
        "luz ambiental infinita": lambda d: d.update(luz_ambiental=inf),
    }
    for nombre, estropear in casos.items():
        datos = escena_base()
        estropear(datos)
        with pytest.raises(ErrorEscena):
            Escena.desde_diccionario(datos)


def test_infinity_en_el_archivo_json():
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = os.path.join(carpeta, "infinito.json")
        with open(ruta, "w") as archivo:
            archivo.write('{"imagen": {"ancho": Infinity, "alto": 2}}')
        with pytest.raises(ErrorEscena):
            Escena.cargar_desde_archivo(ruta)


def test_luces_y_objetos_deben_ser_diccionarios():
    for valor in (5, "texto", [1, 2], None):
        datos = escena_base()
        datos["luces"] = [valor]
        with pytest.raises(ErrorEscena):
            Escena.desde_diccionario(datos)

        datos = escena_base()
        datos["objetos"] = [valor]
        with pytest.raises(ErrorEscena):
            Escena.desde_diccionario(datos)


def test_imagen_y_camara_deben_ser_diccionarios():
    for seccion in ("imagen", "camara"):
        datos = escena_base()
        datos[seccion] = [1, 2, 3]
        with pytest.raises(ErrorEscena):
            Escena.desde_diccionario(datos)


def test_tipo_de_objeto_debe_ser_texto():
    for tipo in (5, ["esfera"], None, True):
        datos = escena_base()
        datos["objetos"][0]["tipo"] = tipo
        with pytest.raises(ErrorEscena):
            Escena.desde_diccionario(datos)


def test_escena_sin_luces_es_valida():
    # Sin luces puntuales solo se ve la luz ambiental; no es un error
    datos = escena_base()
    datos["luces"] = []
    escena = Escena.desde_diccionario(datos)

    assert escena.luces == []


def test_plano_de_la_escena_normaliza_su_normal():
    datos = escena_base()
    datos["objetos"].append(
        {"tipo": "plano", "punto": [0, 0, 0], "normal": [0, 3, 4], "color": [0.5, 0.5, 0.5]})
    plano = Escena.desde_diccionario(datos).objetos[1]

    assert plano.normal.norma() == pytest.approx(1.0)
    assert plano.normal.y == pytest.approx(0.6)
    assert plano.normal.z == pytest.approx(0.8)


def test_plano_con_normal_cero_es_error():
    datos = escena_base()
    datos["objetos"].append(
        {"tipo": "plano", "punto": [0, 0, 0], "normal": [0, 0, 0], "color": [0.5, 0.5, 0.5]})
    with pytest.raises(ErrorEscena):
        Escena.desde_diccionario(datos)

def test_carga_figuras_nuevas_y_reflexion():
    datos = escena_base()
    datos["objetos"] = [
        {"tipo": "triangulo", "v0": [-1, 0, 0], "v1": [1, 0, 0], "v2": [0, 1, 0], "color": [1, 0, 0], "reflexion": 0.25},
        {"tipo": "cubo", "centro": [0, 0, -2], "lado": 2, "color": [0, 1, 0], "reflexion": 0.5},
        {"tipo": "cilindro", "centro": [2, 0, -1], "radio": 0.5, "altura": 2, "color": [0, 0, 1], "reflexion": 0.75},
    ]
    escena = Escena.desde_diccionario(datos)

    assert isinstance(escena.objetos[0], Triangulo)
    assert isinstance(escena.objetos[1], Cubo)
    assert isinstance(escena.objetos[2], Cilindro)
    assert escena.objetos[0].reflexion == pytest.approx(0.25)
    assert escena.objetos[1].reflexion == pytest.approx(0.5)
    assert escena.objetos[2].reflexion == pytest.approx(0.75)


def test_errores_figuras_nuevas_y_reflexion():
    objetos_invalidos = [
        {"tipo": "esfera", "centro": [0, 0, 0], "radio": 1, "color": [1, 1, 1], "reflexion": 1.5},
        {"tipo": "esfera", "centro": [0, 0, 0], "radio": 1, "color": [1, 1, 1], "reflexion": -0.2},
        {"tipo": "esfera", "centro": [0, 0, 0], "radio": 1, "color": [1, 1, 1], "reflexion": True},
        {"tipo": "triangulo", "v0": [0, 0, 0], "v1": [1, 1, 1], "v2": [2, 2, 2], "color": [1, 0, 0]},
        {"tipo": "triangulo", "v0": [0, 0, 0], "v1": [1, 0, 0], "color": [1, 0, 0]},
        {"tipo": "cubo", "centro": [0, 0, 0], "lado": 0, "color": [0, 1, 0]},
        {"tipo": "cilindro", "centro": [0, 0, 0], "radio": 1, "altura": -2, "color": [0, 0, 1]},
        {"tipo": "cilindro", "centro": [0, 0, 0], "radio": 0, "altura": 2, "color": [0, 0, 1]},
    ]
    for obj in objetos_invalidos:
        datos = escena_base()
        datos["objetos"] = [obj]
        with pytest.raises(ErrorEscena):
            Escena.desde_diccionario(datos)