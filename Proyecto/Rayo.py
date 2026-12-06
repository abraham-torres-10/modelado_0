from vector import Vector3

class Rayo:
    """ Representa un rayo en tres dimensiones
    Un rayo tiene un origen y una direccion
    La trayectoria se calcula con la formula  R(t) = O + tD """

    def __init__(self, origin, direction):
        self.origin = origin """ almacena el origen """
        self.direction = direction """ almacena la direccion """

    def point_at(self, t):
        """ Calcula la posicion del rayo para un valor de t """
        return self.origin + self.direction * t