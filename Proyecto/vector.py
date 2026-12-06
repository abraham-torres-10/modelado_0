import math

class Vector3:
    """ Representa un vector en tres dimensiones
    Este tiene tres componentes: x, y, z """

    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z

    # Suma de dos vectores
    # Cuando un objeto esta ubicado en una posicion y quieres desplazarlo
    def __add__(self, otro):
        return Vector3(
            self.x + otro.x,
            self.y + otro.y,
            self.z + otro.z
        )

    # Resta de dos vectores
    # Permite obtener el vector que va de una posicion a otra
    def __sub__(self, otro):
        return Vector3(
            self.x - otro.x,
            self.y - otro.y,
            self.z - otro.z
        )

    # Multiplicacion de un vector por un escalar
    # Podemos cambiar la distancia que representa
    def __mul__(self, escalar):
        return Vector3(
            self.x * escalar,
            self.y * escalar,
            self.z * escalar
        )

    # Se puede tambien escribir: escalar * , o multiplicacion por la izquierda.  
    # Se escribe de dos formas A * 2 Ó 2 * A
    def __rmul__(self, escalar):
        return self.__mul__(escalar)
    
    #Multiplicacion de dos vectores
    def mul_vectores(self, otro):
        return Vector3(self.x * otro.x, self.y * otro.y, self.z * otro.z)
    
    # División entre un escalar
    def __truediv__(self, escalar):
        if escalar == 0:
            raise ZeroDivisionError("No se puede dividir un vector entre cero")
        return Vector3(self.x / escalar, self.y / escalar, self.z / escalar)

    # Producto punto entre dos vectores
    def dot(self, otro):
        return (
            self.x * otro.x +
            self.y * otro.y +
            self.z * otro.z
        )

    #Producto cruz entre dos vectores
    def cruz(self, otro):
        return Vector3(
            self.y * otro.z - self.z * otro.y,
            self.z * otro.x - self.x * otro.z,
            self.x * otro.y - self.y * otro.x
        )

    # Vector opuesto: -v
    def __neg__(self):
        return Vector3(-self.x, -self.y, -self.z)
    
    # Norma o longitud del vector
    # Permite conocer distancias y longitudes
    def norma(self):
        return math.sqrt(
            self.x ** 2 +
            self.y ** 2 +
            self.z ** 2
        )
    
    # Normalizacion del vector
    def normalized(self):
        magnitude = self.norma()

        if magnitude == 0:
            raise ValueError("No se puede normalizar un vector cero")

        return Vector3(
            self.x / magnitude,
            self.y / magnitude,
            self.z / magnitude
        )
