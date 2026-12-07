from vector import Vector3
from rayo import Rayo

import math


def _es_entero(valor):
    """True si es un entero de Python (True y False no cuentan como numeros aqui)."""
    return isinstance(valor, int) and not isinstance(valor, bool)


class Camara:
    """Representa una cámara que observa una escena en tres dimensiones.

    La cámara tiene una posición, un punto al que mira y un campo
    de visión horizontal. También conoce las dimensiones de la imagen.
    """

    def __init__(self, posicion, mira_a, fov, ancho, alto):

        # Primero comprobamos que los datos sean válidos.

        # La posición y el punto al que mira deben ser Vector3 (necesitamos sus operaciones).
        if not isinstance(posicion, Vector3) or not isinstance(mira_a, Vector3):
            raise TypeError("La posición y mira_a deben ser Vector3.")

        # Las dimensiones de la imagen cuentan píxeles, así que deben ser enteras.
        if not _es_entero(ancho) or not _es_entero(alto):
            raise TypeError("El ancho y el alto deben ser números enteros.")

        # Comprobamos que las dimensiones de la imagen sean positivas.
        if ancho <= 0 or alto <= 0:
            raise ValueError("El ancho y el alto deben ser positivos.")

        # Comprobamos que el campo de visión esté entre 0 y 180 grados.
        if not 0 < fov < 180:
            raise ValueError("El campo de visión debe estar entre 0 y 180 grados.")

        # Calculamos la dirección hacia el punto al que mira la cámara.
        # Restamos la posición de la cámara al punto de destino.
        direccion = mira_a - posicion

        # La cámara no puede mirar hacia su propia posición.
        if direccion.norma() == 0:
            raise ValueError("La cámara no puede mirar hacia su propia posición.")

        # Guardamos la posición desde donde observa la cámara.
        self.posicion = posicion

        # Normalizamos la dirección para obtener un vector unitario.
        self.direccion = direccion.normalized()

        # Guardamos el campo de visión horizontal en grados.
        self.fov = fov

        # Guardamos las dimensiones de la imagen.
        self.ancho = ancho
        self.alto = alto

        # Definimos el vector vertical de referencia del mundo.
        arriba_mundo = Vector3(0, 1, 0)

        # Calculamos el vector horizontal de la cámara.
        # El producto cruz permite obtener un vector perpendicular
        # a la dirección de la cámara y al vector vertical de referencia.
        derecha = self.direccion.cruz(arriba_mundo)

        # Si la cámara apunta directamente hacia arriba o hacia abajo,
        # usamos otro vector de referencia para evitar una normalización nula.
        if derecha.norma() < 1e-6:
            arriba_mundo = Vector3(0, 0, 1)
            derecha = self.direccion.cruz(arriba_mundo)

        # Normalizamos el vector horizontal.
        self.derecha = derecha.normalized()

        # Calculamos el vector vertical propio de la cámara.
        # Así obtenemos tres direcciones perpendiculares entre sí.
        self.arriba = self.derecha.cruz(self.direccion).normalized()

        # Convertimos el campo de visión de grados a radianes.
        fov_radianes = math.radians(self.fov)

        # Calculamos la mitad del ancho del plano de imagen.
        # La tangente permite relacionar el ángulo de visión con la distancia.
        self.mitad_ancho = math.tan(fov_radianes / 2)

        # Calculamos la mitad de la altura del plano de imagen.
        # Utilizamos la relación entre el ancho y el alto de la imagen.
        relacion_aspecto = self.ancho / self.alto
        self.mitad_alto = self.mitad_ancho / relacion_aspecto

    def generar_rayo(self, x, y):
        """Genera un rayo que parte de la cámara y atraviesa un píxel.

        Recibe las coordenadas x e y del píxel y devuelve un objeto Rayo.
        """

        # Las coordenadas de un píxel son números enteros (columna x, fila y).
        if not _es_entero(x) or not _es_entero(y):
            raise TypeError("Las coordenadas del píxel deben ser números enteros.")

        # Comprobamos que las coordenadas estén dentro de la imagen.
        if not (0 <= x < self.ancho and 0 <= y < self.alto):
            raise ValueError("Las coordenadas del píxel están fuera de la imagen.")

        # Convertimos la coordenada horizontal del píxel
        # a un valor entre -1 y 1, considerando el centro del píxel.
        coordenada_x = (2 * (x + 0.5) / self.ancho) - 1

        # Convertimos la coordenada vertical del píxel.
        # Invertimos el eje porque las filas de la imagen comienzan arriba,
        # mientras que en nuestra escena el eje y apunta hacia arriba.
        coordenada_y = 1 - (2 * (y + 0.5) / self.alto)

        # Ajustamos las coordenadas al tamaño del plano de imagen.
        desplazamiento_x = coordenada_x * self.mitad_ancho
        desplazamiento_y = coordenada_y * self.mitad_alto

        # Construimos la dirección del rayo utilizando los tres ejes
        # de la cámara: dirección, derecha y arriba.
        direccion_rayo = (
            self.direccion
            + self.derecha * desplazamiento_x
            + self.arriba * desplazamiento_y
        )

        # Creamos y devolvemos el rayo desde la posición de la cámara.
        # (Rayo ya normaliza la dirección por su cuenta.)
        return Rayo(self.posicion, direccion_rayo)