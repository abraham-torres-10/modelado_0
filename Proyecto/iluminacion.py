from vector import Vector3


class Luz:
    """Luz puntual con una posicion y una intensidad."""

    def __init__(self, posicion, intensidad=1.0):
        self.posicion = posicion
        self.intensidad = intensidad


def calcular_difuso(punto, normal, luz, color):
    """Iluminacion difusa (Lambert): factor = max(0, N · L) * intensidad.

    punto:  Vector3 donde el rayo toco la superficie
    normal: Vector3 unitario de la superficie en ese punto
    color:  tupla (r, g, b) con valores de 0 a 255
    Devuelve el color (r, g, b) multiplicado por el factor.
    """
    direccion_luz = (luz.posicion - punto).normalized()
    factor = max(0.0, normal.dot(direccion_luz)) * luz.intensidad

    return tuple(min(255, canal * factor) for canal in color)