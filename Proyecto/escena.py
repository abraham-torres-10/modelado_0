import json
import math
import os

from vector import Vector3
from camara import Camara
from iluminacion import Luz
from objeto import Esfera, Plano, Triangulo, Cubo, Cilindro

class ErrorEscena(Exception):
    """Error en el archivo de escena
    El mensaje está escrito para el usuario final, asi que raytracer.py
    solo necesita mostrarlo y terminar sin imprimir un traceback
    """
# Funciones de validación
# Cada una recibe el valor leído del JSON y el nombre del campo (para que el
# mensaje de error diga exactamente donde está el problema). 
# Si el valor es correcto lo devuelven, de lo contrario lanzan ErrorEscena
def _obtener(datos, clave, donde="la escena"):
    """Devuelve datos[clave] o avisa que falta
    datos: deberia ser un diccionario ya que si no lo es tambien se reporta como falta
    clave: nombre del campo que se busca
    donde: seccion donde se busca, solo se usa para el mensaje de error
    """
    if not isinstance(datos, dict) or clave not in datos:
        raise ErrorEscena(f"Falta '{clave}' en {donde}")
    return datos[clave]


def _diccionario(valor, nombre):
    """Comprueba que el dato sea un objeto JSON con llaves y lo devuelve"""
    if not isinstance(valor, dict):
        raise ErrorEscena(f"'{nombre}' debe ser un objeto JSON con llaves")
    return valor

def _numero(valor, nombre):
    """Comprueba que el dato sea un numero real finito y lo devuelve"""
    # En Python bool es subclase de int, asi que True se colaria como 1
    # Lo descartamos explicitamente porque en el JSON no es un numero
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ErrorEscena(f"'{nombre}' debe ser un numero")

    # Descartamos inf y nan, romperian las operaciones de los vectores
    if not math.isfinite(valor):
        raise ErrorEscena(f"'{nombre}' debe ser un número finito")
    return valor

def _positivo(valor, nombre):
    """Numero estrictamente mayor que cero radio, ancho, alto"""
    _numero(valor, nombre)
    if valor <= 0:
        raise ErrorEscena(f"'{nombre}' debe ser positivo")
    return valor

def _no_negativo(valor, nombre):
    """Numero mayor o igual que cero luz ambiental, intensidad de luz"""
    _numero(valor, nombre)
    if valor < 0:
        raise ErrorEscena(f"'{nombre}' no puede ser negativo")
    return valor


def _vector(valor, nombre):
    """Convierte una lista JSON [x, y, z] en un Vector3
    La lista debe tener exactamente 3 componentes y todas deben ser numeros
    """
    if not isinstance(valor, list) or len(valor) != 3:
        raise ErrorEscena(f"'{nombre}' debe ser una lista de 3 numeros")
    for componente in valor:
        _numero(componente, nombre)
    return Vector3(valor[0], valor[1], valor[2])

def _color(valor, nombre):
    """Convierte una lista JSON [r, g, b] en un Vector3 de color
    Es un vector normal adems, cada componente debe estar en [0, 1]
    """
    color = _vector(valor, nombre)
    if not (0 <= color.x <= 1 and 0 <= color.y <= 1 and 0 <= color.z <= 1):
        raise ErrorEscena(f"'{nombre}' debe tener valores entre 0 y 1")
    return color

class Escena:
    """Todo lo que hace falta para dibujar: imagen, camara, luces y objetos
    Atributos:
        ancho, alto:   tamaño de la imagen en pixeles (enteros positivos)
        camara:        instancia de Camara ya construida
        fondo:         Vector3 con el color que se ve cuando un rayo no choca con nada
        luz_ambiental: factor escalar (a en la fórmula de Lambert)
        luces:         lista de instancias de Luz
        objetos:       lista de Esfera y Plano
    """

    def __init__(self, ancho, alto, camara, fondo, luz_ambiental, luces, objetos):
        self.ancho = ancho
        self.alto = alto
        self.camara = camara
        self.fondo = fondo
        self.luz_ambiental = luz_ambiental
        self.luces = luces
        self.objetos = objetos

    @staticmethod
    def cargar_desde_archivo(ruta):
        """Lee un archivo JSON y devuelve la Escena que describe
        ruta: ruta del archivo de escena
        Lanza ErrorEscena (con un mensaje claro) si el archivo no existe,
        no se puede leer, no es un JSON valido o su contenido es incorrecto
        """
        # Primero revisamos que el archivo exista para dar un mensaje específico
        if not os.path.exists(ruta):
            raise ErrorEscena(f"El archivo '{ruta}' no existe")
        try:
            with open(ruta, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
        except json.JSONDecodeError as error:
            # El JSON esta mal escrito (coma de mas, llave sin cerrar, etc)
            raise ErrorEscena(f"El archivo '{ruta}' no es un JSON válido: {error}")
        except (OSError, UnicodeDecodeError) as error:
            # No hay permisos, es un directorio, no está en UTF-8
            raise ErrorEscena(f"No se pudo leer '{ruta}': {error}")

        # El JSON es valido; ahora revisamos que tenga el formato esperado
        return Escena.desde_diccionario(datos)

    @staticmethod
    def desde_diccionario(datos):
        """Construye una Escena a partir de un diccionario ya leido del JSON
        Esta separado de cargar_desde_archivo para poder probar la lectura
        de la escena en las pruebas unitarias sin crear archivos
        datos: diccionario con las claves imagen, camara, fondo,
               luz_ambiental, luces y objetos
        Lanza ErrorEscena si falta algún campo o tiene un valor incorrecto
        """
        # Imagen 
        imagen = _diccionario(_obtener(datos, "imagen"), "imagen")
        ancho = _positivo(_obtener(imagen, "ancho", "imagen"), "imagen.ancho")
        alto = _positivo(_obtener(imagen, "alto", "imagen"), "imagen.alto")

        # Los píxeles no se pueden partir: 400.5 no es un ancho valido
        # (Aceptamos 400.0 porque vale lo mismo que 400)
        if ancho != int(ancho) or alto != int(alto):
            raise ErrorEscena("'imagen.ancho' e 'imagen.alto' deben ser enteros")
        ancho = int(ancho)
        alto = int(alto)

        # Camara
        datos_camara = _diccionario(_obtener(datos, "camara"), "camara")
        posicion = _vector(_obtener(datos_camara, "posicion", "camara"), "camara.posicion")
        mira_a = _vector(_obtener(datos_camara, "mira_a", "camara"), "camara.mira_a")
        fov = _numero(_obtener(datos_camara, "fov", "camara"), "camara.fov")

        # El campo de visióo horizontal solo tiene sentido entre 0 y 180 grados
        if not (0 < fov < 180):
            raise ErrorEscena("'camara.fov' debe estar entre 0 y 180 grados")

        # Si posicion y mira_a coinciden no hay direccion de vision
        if (mira_a - posicion).norma() == 0:
            raise ErrorEscena("La camara no puede mirar hacia su propia posicion")
        camara = Camara(posicion, mira_a, fov, ancho, alto)

        # Fondo y luz ambiental 
        fondo = _color(_obtener(datos, "fondo"), "fondo")
        luz_ambiental = _no_negativo(_obtener(datos, "luz_ambiental"), "luz_ambiental")

        # Luces 
        lista_luces = _obtener(datos, "luces")
        if not isinstance(lista_luces, list):
            raise ErrorEscena("'luces' debe ser una lista")
        luces = []
        # Numeramos desde 1 para que el mensaje diga luces[1] como lo
        # contaria normalmente
        for n, item in enumerate(lista_luces, start=1):
            donde = f"luces[{n}]"
            _diccionario(item, donde)
            posicion_luz = _vector(_obtener(item, "posicion", donde), donde + ".posicion")
            intensidad = _no_negativo(_obtener(item, "intensidad", donde), donde + ".intensidad")
            luces.append(Luz(posicion_luz, intensidad))

        # Objetos 
        lista_objetos = _obtener(datos, "objetos")
        if not isinstance(lista_objetos, list):
            raise ErrorEscena("'objetos' debe ser una lista")
        objetos = []
        for n, item in enumerate(lista_objetos, start=1):
            donde = f"objetos[{n}]"
            _diccionario(item, donde)
            tipo = _obtener(item, "tipo", donde)
            if not isinstance(tipo, str):
                raise ErrorEscena(f"'{donde}.tipo' debe ser texto")

            # El color es el unico campo que comparten todos los tipos de objeto
            color = _color(_obtener(item, "color", donde), donde + ".color")

            # Si el JSON incluye reflexion, validamos que sea un numero entre 0 y 1
            reflexion = 0.0
            if "reflexion" in item:
                reflexion = _numero(item["reflexion"], donde + ".reflexion")
                if not (0.0 <= reflexion <= 1.0):
                    raise ErrorEscena(f"'{donde}.reflexion' debe estar entre 0 y 1")

            # Cada tipo de objeto tiene sus propios campos
            if tipo == "esfera":
                centro = _vector(_obtener(item, "centro", donde), donde + ".centro")
                radio = _positivo(_obtener(item, "radio", donde), donde + ".radio")
                objetos.append(Esfera(centro, radio, color, reflexion))
            elif tipo == "plano":
                punto = _vector(_obtener(item, "punto", donde), donde + ".punto")
                normal = _vector(_obtener(item, "normal", donde), donde + ".normal")
                # Plano.__init__ normaliza la normal, y no se puede normalizar el vector cero
                if normal.norma() == 0:
                    raise ErrorEscena(f"'{donde}.normal' no puede ser el vector cero")
                objetos.append(Plano(punto, normal, color, reflexion))
            elif tipo == "triangulo":
                v0 = _vector(_obtener(item, "v0", donde), donde + ".v0")
                v1 = _vector(_obtener(item, "v1", donde), donde + ".v1")
                v2 = _vector(_obtener(item, "v2", donde), donde + ".v2")
                if (v1 - v0).cruz(v2 - v0).norma() < 1e-9:
                    raise ErrorEscena(f"Los vertices de '{donde}' no pueden ser colineales")
                objetos.append(Triangulo(v0, v1, v2, color, reflexion))
            elif tipo == "cubo":
                centro = _vector(_obtener(item, "centro", donde), donde + ".centro")
                lado = _positivo(_obtener(item, "lado", donde), donde + ".lado")
                objetos.append(Cubo(centro, lado, color, reflexion))
            elif tipo == "cilindro":
                centro = _vector(_obtener(item, "centro", donde), donde + ".centro")
                radio = _positivo(_obtener(item, "radio", donde), donde + ".radio")
                altura = _positivo(_obtener(item, "altura", donde), donde + ".altura")
                objetos.append(Cilindro(centro, radio, altura, color, reflexion))
            else:
                raise ErrorEscena(f"{donde} tiene un tipo desconocido: {tipo!r}")
        return Escena(ancho, alto, camara, fondo, luz_ambiental, luces, objetos)