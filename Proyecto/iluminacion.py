from vector import Vector3
from rayo import Rayo

class Luz:
    """Luz puntual con una posicion y una intensidad."""
    def __init__(self, posicion, intensidad=1.0):
        # Una luz con intensidad negativa "quitaria" luz, asi que no se permite.
        if intensidad < 0:
            raise ValueError("La intensidad de la luz no puede ser negativa.")
        self.posicion = posicion
        self.intensidad = intensidad

def calcular_difuso(punto, normal, luz):
    """Iluminacion difusa (Lambert): factor = max(0, N · L) * intensidad.
    punto:  Vector3 donde el rayo toco la superficie
    normal: Vector3 unitario de la superficie en ese punto"""
    vector_a_luz = luz.posicion - punto
    # Si la luz esta exactamente en el punto no hay direccion que calcular
    if vector_a_luz.norma() == 0:
        return 0.0
    direccion_luz = vector_a_luz.normalized()
    return max(0.0, normal.dot(direccion_luz) * luz.intensidad)

def en_sombra(punto, normal, luz, objetos, epsilon=1e-4):
    """Indica si algun objeto bloquea el paso entre el punto y la luz."""
    origen_sombra = punto + normal * epsilon
    vector_a_luz = luz.posicion - origen_sombra
    distancia_luz = vector_a_luz.norma()

    if distancia_luz == 0:
        return False
    rayo_sombra = Rayo(origen_sombra, vector_a_luz.normalized())
    for objeto in objetos:
        t = objeto.interseccion(rayo_sombra)
        if t is not None and t < distancia_luz:
            return True
    return False

def calcular_iluminacion(punto, normal, color, luz_ambiental, luces, objetos=()):
    """Calcula el color final con luz ambiental, luces puntuales y sombras:
    color=         c * (a + sum_i(difuso_i)), limitado a [0, 1].
    color:         Vector3 con valores de 0 a 1
    luz_ambiental: factor escalar
    luces:         lista de instancias de Luz
    objetos:       lista de objetos de la escena
    Devuelve un Vector3 con cada canal limitado a [0, 1]."""
    factor_total = luz_ambiental
    for luz in luces:
        factor_difuso = calcular_difuso(punto, normal, luz)
        # Solo lanzamos rayo de sombra si la luz esta de frente a la superficie
        if factor_difuso > 0.0 and not en_sombra(punto, normal, luz, objetos):
            factor_total += factor_difuso

    return Vector3(
        min(1.0, max(0.0, color.x * factor_total)),
        min(1.0, max(0.0, color.y * factor_total)),
        min(1.0, max(0.0, color.z * factor_total))
    )