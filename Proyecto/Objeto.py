import math

class Objeto:
    """Clase base para los objetos geométricos de la escena."""

    def __init__(self, color):
        self.color = color

    def interseccion(self, rayo):
        raise NotImplementedError

    def normal_en(self, punto):
        raise NotImplementedError


class Esfera(Objeto):
    """Representa una esfera en tres dimensiones.
    La esfera tiene un centro, un radio y un color.
    """

    def __init__(self, centro, radio, color=None):
        super().__init__(color)
        self.centro = centro
        self.radio = radio

    # Calcula la primera intersección positiva entre un rayo y esta esfera.
    # Devuelve el valor de t si existe intersección; si no existe devuelve None.
    def interseccion(self, rayo):
        
        # Vector desde el centro de la esfera hasta el origen del rayo: OC = O - C
        oc = rayo.origen - self.centro

        # Coeficientes de la ecuación cuadrática.
        a = rayo.direccion.dot(rayo.direccion)
        # Es el producto punto de la dirección consigo misma.

        b = 2 * oc.dot(rayo.direccion)
        # Calcular b = 2(OC · D).

        c = oc.dot(oc) - self.radio ** 2
        # Calcular c = OC · OC - r².

        # Se calcula el discriminante.
        discriminante = b ** 2 - 4 * a * c
        # Se utiliza el discriminante para saber si existe la intersección.
        # Matemáticamente la fórmula es disc = b² - 4ac.

        # Si es negativo entonces no hay intersección real.
        if discriminante < 0:
            return None

        # Calculamos las dos posibles intersecciones.
        # Aplicamos la fórmula general de segundo grado.
        # Obtenemos dos posibles valores de t.
        raiz = math.sqrt(discriminante)

        t1 = (-b - raiz) / (2 * a)
        t2 = (-b + raiz) / (2 * a)

        # Buscamos la primera intersección positiva.
        # Nos ayuda a evitar considerar como válida una intersección
        # que está en el mismo origen del rayo.
        epsilon = 1e-6

        if t1 > epsilon:
            return t1

        if t2 > epsilon:
            return t2

        # Las intersecciones están detrás del origen.
        return None

    def normal_en(self, punto):
        """Devuelve la normal unitaria de la esfera en un punto."""
        return (punto - self.centro).normalized()
    
    class Plano(Objeto):
        
        """Representa un plano en tres dimensiones.
        El plano tiene un punto, una normal y un color.
        """

    def __init__(self, punto, normal, color=None):
        super().__init__(color)
        self.punto = punto
        self.normal = normal.normalized()

    # Calcula la interseccion entre un rayo y este plano.
    # Devuelve el valor de t si existe una interseccion positiva.
    # Si el rayo es paralelo o la interseccion esta detras del origen, devuelve None.
    def interseccion(self, rayo):

        # Calculamos el producto punto entre la direccion del rayo y la normal del plano.
        denominador = rayo.direccion.dot(self.normal)

        # Si el denominador es cero, el rayo es paralelo al plano.
        epsilon = 1e-6

        if abs(denominador) < epsilon:
            return None

        # Vector desde el origen del rayo hasta un punto del plano.
        diferencia = self.punto - rayo.origen

        # Calculamos el valor de t mediante la ecuacion del plano.
        t = diferencia.dot(self.normal) / denominador

        # Comprobamos que la interseccion este delante del origen.
        if t > epsilon:
            return t

        # La interseccion esta detras del origen o en el origen.
        return None
    
    # Devuelve la normal unitaria del plano.
    def normal_en(self, punto):    
        return self.normal