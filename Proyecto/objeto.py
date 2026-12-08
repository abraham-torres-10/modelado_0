import math

from vector import Vector3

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

class Triangulo(Objeto):
    """Representa un triangulo en tres dimensiones definido por tres vertices"""
    def __init__(self, v0, v1, v2, color=None, reflexion=0.0):
        super().__init__(color, reflexion)
        self.v0 = v0
        self.v1 = v1
        self.v2 = v2
        self.arista1 = v1 - v0
        self.arista2 = v2 - v0

        # El producto cruz de dos aristas nos da la direccion perpendicular al triangulo
        normal_bruta = self.arista1.cruz(self.arista2)
        if normal_bruta.norma() < 1e-9:
            raise ValueError("Los vertices del triangulo no pueden ser colineales.")
        self.normal = normal_bruta.normalized()

    # Algoritmo de Moller-Trumbore para interseccion rayo-triangulo
    def interseccion(self, rayo):
        epsilon_paralelo = 1e-6
        h = rayo.direccion.cruz(self.arista2)
        determinante = self.arista1.dot(h)

        # Si el determinante es casi cero, el rayo es paralelo al triangulo
        if abs(determinante) < epsilon_paralelo:
            return None

        inverso = 1.0 / determinante
        s = rayo.origen - self.v0
        u = inverso * s.dot(h)
        if u < 0.0 or u > 1.0:
            return None

        q = s.cruz(self.arista1)
        v = inverso * rayo.direccion.dot(q)
        if v < 0.0 or u + v > 1.0:
            return None

        t = inverso * self.arista2.dot(q)
        epsilon = 1e-4
        if t > epsilon:
            return t
        return None

    def normal_en(self, punto):
        return self.normal


class Cubo(Objeto):
    """Representa un cubo alineado a los ejes con un centro y longitud de lado"""
    def __init__(self, centro, lado, color=None, reflexion=0.0):
        super().__init__(color, reflexion)
        if lado <= 0:
            raise ValueError("El lado del cubo debe ser positivo.")
        self.centro = centro
        self.lado = lado
        mitad = lado / 2.0
        self.minimo = Vector3(centro.x - mitad, centro.y - mitad, centro.z - mitad)
        self.maximo = Vector3(centro.x + mitad, centro.y + mitad, centro.z + mitad)

    # Metodo de intervalos en los tres ejes X, Y, Z
    def interseccion(self, rayo):
        t_entrada = -math.inf
        t_salida = math.inf
        ejes = (
            (rayo.origen.x, rayo.direccion.x, self.minimo.x, self.maximo.x),
            (rayo.origen.y, rayo.direccion.y, self.minimo.y, self.maximo.y),
            (rayo.origen.z, rayo.direccion.z, self.minimo.z, self.maximo.z),
        )

        for origen_e, dir_e, min_e, max_e in ejes:
            if abs(dir_e) < 1e-9:
                if origen_e < min_e or origen_e > max_e:
                    return None
            else:
                t1 = (min_e - origen_e) / dir_e
                t2 = (max_e - origen_e) / dir_e
                if t1 > t2:
                    t1, t2 = t2, t1
                t_entrada = max(t_entrada, t1)
                t_salida = min(t_salida, t2)
                if t_entrada > t_salida:
                    return None

        epsilon = 1e-4
        if t_entrada > epsilon:
            return t_entrada
        if t_salida > epsilon:
            return t_salida
        return None

    def normal_en(self, punto):
        # Buscamos a cual de las 6 caras pertenece el punto de impacto
        caras = (
            (abs(punto.x - self.minimo.x), Vector3(-1, 0, 0)),
            (abs(punto.x - self.maximo.x), Vector3(1, 0, 0)),
            (abs(punto.y - self.minimo.y), Vector3(0, -1, 0)),
            (abs(punto.y - self.maximo.y), Vector3(0, 1, 0)),
            (abs(punto.z - self.minimo.z), Vector3(0, 0, -1)),
            (abs(punto.z - self.maximo.z), Vector3(0, 0, 1)),
        )
        return min(caras, key=lambda par: par[0])[1]


class Cilindro(Objeto):
    """Representa un cilindro vertical cerrado con centro, radio y altura"""
    def __init__(self, centro, radio, altura, color=None, reflexion=0.0):
        super().__init__(color, reflexion)
        if radio <= 0 or altura <= 0:
            raise ValueError("El radio y la altura del cilindro deben ser positivos.")
        self.centro = centro
        self.radio = radio
        self.altura = altura
        self.y_min = centro.y - altura / 2.0
        self.y_max = centro.y + altura / 2.0

    def interseccion(self, rayo):
        epsilon = 1e-4
        candidatos = []

        ox = rayo.origen.x - self.centro.x
        oz = rayo.origen.z - self.centro.z
        dx = rayo.direccion.x
        dz = rayo.direccion.z

        # 1. Pared lateral: ecuacion cuadratica en (x, z) acotada entre y_min y y_max
        a = dx * dx + dz * dz
        if a > 1e-9:
            b = 2.0 * (ox * dx + oz * dz)
            c = ox * ox + oz * oz - self.radio ** 2
            discriminante = b * b - 4.0 * a * c
            if discriminante >= 0:
                raiz = math.sqrt(discriminante)
                for t in ((-b - raiz) / (2.0 * a), (-b + raiz) / (2.0 * a)):
                    if t > epsilon:
                        y = rayo.origen.y + t * rayo.direccion.y
                        if self.y_min <= y <= self.y_max:
                            candidatos.append(t)

        # 2. Tapas inferior y superior en y_min y y_max
        if abs(rayo.direccion.y) > 1e-9:
            for y_tapa in (self.y_min, self.y_max):
                t = (y_tapa - rayo.origen.y) / rayo.direccion.y
                if t > epsilon:
                    px = ox + t * dx
                    pz = oz + t * dz
                    if px * px + pz * pz <= self.radio ** 2:
                        candidatos.append(t)

        if not candidatos:
            return None
        return min(candidatos)

    def normal_en(self, punto):
        if abs(punto.y - self.y_max) < 1e-4:
            return Vector3(0, 1, 0)
        if abs(punto.y - self.y_min) < 1e-4:
            return Vector3(0, -1, 0)
        return Vector3(punto.x - self.centro.x, 0.0, punto.z - self.centro.z).normalized()
    
    # Devuelve la normal unitaria del plano
    # El renderizador la invierte si el rayo llega por la cara de atras
    def normal_en(self, punto):
        return self.normal