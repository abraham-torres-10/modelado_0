import math

class Objeto:
    """Clase base para los objetos geometricos de la escena"""
    def __init__(self, color, reflexion=0.0):
        if not (0.0 <= reflexion <= 1.0):
            raise ValueError("La reflexion debe estar entre 0 y 1.")
        self.color = color
        self.reflexion = reflexion

    def interseccion(self, rayo):
        raise NotImplementedError

    def normal_en(self, punto):
        raise NotImplementedError

class Esfera(Objeto):
    """Representa una esfera en tres dimensiones 
    La esfera tiene un centro, un radio y un color
    """
    def __init__(self, centro, radio, color=None, reflexion=0.0):
        super().__init__(color, reflexion)
        # Comprobamos que el radio sea positivo ya que una esfera con radio 0 o negativo no existe
        if radio <= 0:
            raise ValueError("El radio de la esfera debe ser positivo.")
        self.centro = centro
        self.radio = radio

    # Calcula la primera interseccion positiva entre un rayo y esta esfera
    # Devuelve el valor de t si existe interseccion en caso de que no exista devuelve None
    def interseccion(self, rayo):

        # Vector desde el centro de la esfera hasta el origen del rayo, la formula es OC = O - C
        oc = rayo.origen - self.centro

        # Coeficientes de la ecuacion cuadratica
        a = rayo.direccion.dot(rayo.direccion)
        # Es el producto punto de la direccion consigo misma

        b = 2 * oc.dot(rayo.direccion)
        # Calcular b = 2(OC * D)

        c = oc.dot(oc) - self.radio ** 2
        # Calcular c = OC * OC - r²

        # Como el rayo siempre tiene direccion unitaria, a vale 1 y nunca es cero
        # Aun asi protegemos la division entre 2a por si hay una direccion nula
        if a == 0:
            return None

        # Se calcula el discriminante
        discriminante = b ** 2 - 4 * a * c
        # Se utiliza el discriminante para saber si existe la interseccion
        # Su formula es disc = b² - 4ac

        # Si es negativo entonces no hay interseccion real
        if discriminante < 0:
            return None

        # Calculamos las dos posibles intersecciones
        # Aplicamos la formula general de segundo grado
        # Obtenemos dos posibles valores de t
        raiz = math.sqrt(discriminante)

        t1 = (-b - raiz) / (2 * a)
        t2 = (-b + raiz) / (2 * a)

        # Buscamos la primera interseccion positiva
        # Nos ayuda a evitar considerar como valida una interseccion
        # que esta en el mismo origen del rayo 
        # 1e-4 es el valor que usa la guia, con 1e-6 aparece sombra
        epsilon = 1e-4
        if t1 > epsilon:
            return t1
        if t2 > epsilon:
            return t2
        # Las intersecciones están detras del origen
        return None
    def normal_en(self, punto):
        """Devuelve la normal unitaria de la esfera en un punto"""
        return (punto - self.centro).normalized()

class Plano(Objeto):
    """Representa un plano en tres dimensiones
    El plano tiene un punto, una normal y un color
    """
    def __init__(self, punto, normal, color=None, reflexion=0.0):
        super().__init__(color, reflexion)
        self.punto = punto
        self.normal = normal.normalized()

    # Calcula la interseccion entre un rayo y este plano
    # Devuelve el valor de t si existe una interseccion positiva
    # Si el rayo es paralelo o la interseccion esta detras del origen entonces devuelve None
    def interseccion(self, rayo):

        # Calculamos el producto punto entre la direccion del rayo y la normal del plano
        denominador = rayo.direccion.dot(self.normal)

        # Si el denominador es casi cero el rayo es paralelo al plano
        epsilon_paralelo = 1e-6
        if abs(denominador) < epsilon_paralelo:
            return None

        # Vector desde el origen del rayo hasta un punto del plano
        diferencia = self.punto - rayo.origen

        # Calculamos el valor de t mediante la ecuacion del plano
        t = diferencia.dot(self.normal) / denominador

        # Comprobamos que la interseccion este delante del origen
        epsilon = 1e-4
        if t > epsilon:
            return t

        # La interseccion esta detras del origen o en el origen
        return None

    # Devuelve la normal unitaria del plano
    # El renderizador la invierte si el rayo llega por la cara de atras
    def normal_en(self, punto):
        return self.normal