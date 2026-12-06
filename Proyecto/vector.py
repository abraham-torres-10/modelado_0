import math

class Vector3:
    """ Representa un vector en tres dimensiones
    Este tiene tres componentes: x, y, z """

    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z

    # Suma de dos vectores
    """ Cuando un objeto esta ubicado en una posicion y quieres desplazarlo """
    def __add__(self, other):
        return Vector3(
            self.x + other.x,
            self.y + other.y,
            self.z + other.z
        )

    # Resta de dos vectores
    """ Permite obtener el vector que va de una posicion a otra """
    def __sub__(self, other):
        return Vector3(
            self.x - other.x,
            self.y - other.y,
            self.z - other.z
        )

    # Multiplicacion de un vector por un escalar
    """ Podemos cambiar la distancia que representa """
    def __mul__(self, scalar):
        return Vector3(
            self.x * scalar,
            self.y * scalar,
            self.z * scalar
        )

    # Se puede tambien escribir: escalar * 
    """ se escribe de dos forma A * 2 Ó 2 * A
    """
    def __rmul__(self, scalar):
        return self.__mul__(scalar)

    # Producto punto entre dos vectores
    def dot(self, other):
        return (
            self.x * other.x +
            self.y * other.y +
            self.z * other.z
        )

    # Norma o longitud del vector
    """ Permite conocer distancias y longitudes """
    def norm(self):
        return math.sqrt(
            self.x ** 2 +
            self.y ** 2 +
            self.z ** 2
        )
    
    # Normalizacion del vector
    def normalized(self):
        magnitude = self.norm()

        if magnitude == 0:
            raise ValueError("No se puede normalizar un vector cero")

        return Vector3(
            self.x / magnitude,
            self.y / magnitude,
            self.z / magnitude
        )
        