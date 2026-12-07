import multiprocessing

from vector import Vector3
from rayo import Rayo
from iluminacion import calcular_iluminacion

def _es_entero(valor):
    """True si es un entero de Python (excluyendo True y False)"""
    return isinstance(valor, int) and not isinstance(valor, bool)

def interseccion_mas_cercana(rayo, objetos):
    """Busca el primer objeto con el que choca el rayo
    Devuelve una tupla (objeto, t) con la intersección positiva más cercana,
    o (None, None) si el rayo no golpea ningún objeto
    """
    objeto_cercano = None
    t_minimo = None
    for objeto in objetos:
        t = objeto.interseccion(rayo)
        if t is not None and (t_minimo is None or t < t_minimo):
            t_minimo = t
            objeto_cercano = objeto
    return objeto_cercano, t_minimo

def trazar_rayo(rayo, escena, rebotes =3):
    """Calcula el color (Vector3 en [0, 1]) que observa un rayo en la escena"""
    objeto, t = interseccion_mas_cercana(rayo, escena.objetos)
    # Si no choca con ningún objeto, se ve el color de fondo de la escena
    if objeto is None:
        return escena.fondo
    # Calculamos el punto exacto de impacto y la normal de la superficie
    punto = rayo.point_at(t)
    normal = objeto.normal_en(punto)
    # Si el rayo golpea la superficie por la cara de atras (por ejemplo en un plano),
    # invertimos la normal para que apunte hacia el lado desde donde llega el rayo
    if rayo.direccion.dot(normal) > 0:
        normal = -normal
    color_base = calcular_iluminacion(
        punto,
        normal,
        objeto.color,
        escena.luz_ambiental,
        escena.luces,
        escena.objetos,
    )

    # Si el objeto refleja y quedan rebotes, trazamos el rayo reflejado, con formula: R = D - 2(D · N)N
    if objeto.reflexion > 0.0 and rebotes > 0:
        direccion_reflejada = rayo.direccion - normal * (2.0 * rayo.direccion.dot(normal))
        rayo_reflejado = Rayo(punto + normal * 1e-4, direccion_reflejada)
        color_reflejado = trazar_rayo(rayo_reflejado, escena, rebotes - 1)
        return color_base * (1.0 - objeto.reflexion) + color_reflejado * objeto.reflexion

    return color_base

def renderizar_fila(escena, y):
    """Calcula los colores de todos los píxeles de la fila y"""
    fila = []
    for x in range(escena.ancho):
        rayo = escena.camara.generar_rayo(x, y)
        color = trazar_rayo(rayo, escena)
        fila.append(color)
    return fila

def _renderizar_bloque(tarea):
    """Funcion auxiliar para multiprocessing, aqui renderiza un rango de filas [inicio, fin).
    Debe estar definida a nivel de módulo para que los procesos hijos puedan serializarla
    """
    escena, fila_inicio, fila_fin = tarea
    return [renderizar_fila(escena, y) for y in range(fila_inicio, fila_fin)]

def _dividir_filas(alto, num_bloques):
    """Divide las filas [0, alto) en bloques contiguos equilibrados"""
    num_bloques = max(1, min(alto, num_bloques))
    base = alto // num_bloques
    sobrantes = alto % num_bloques
    rangos = []
    inicio = 0
    for i in range(num_bloques):
        cantidad = base + (1 if i < sobrantes else 0)
        fin = inicio + cantidad
        rangos.append((inicio, fin))
        inicio = fin
    return rangos

def renderizar(escena, trabajadores=1):
    """Genera la matriz de píxeles (alto x ancho) con colores Vector3 en [0, 1]
    Con trabajadores == 1 el calculo es completamente secuencial
    Con trabajadores > 1 reparte bloques de filas entre varios procesos
    """
    if not _es_entero(trabajadores):
        raise TypeError("El numero de trabajadores debe ser un entero")
    if trabajadores <= 0:
        raise ValueError("El numero de trabajadores debe ser al menos 1")
    # Requerimiento 9: con 1 trabajador el calculo es secuencial
    if trabajadores == 1:
        return [renderizar_fila(escena, y) for y in range(escena.alto)]
    # Usamos varios bloques por trabajador para balancear filas rapidas (cielo)
    # con filas más pesadas (objetos y sombras)
    num_bloques = min(escena.alto, trabajadores * 4)
    rangos = _dividir_filas(escena.alto, num_bloques)
    tareas = [(escena, inicio, fin) for inicio, fin in rangos]
    imagen = []
    with multiprocessing.Pool(processes=trabajadores) as pool:
        for bloque in pool.map(_renderizar_bloque, tareas):
            imagen.extend(bloque)
    return imagen

def _canal_a_byte(valor):
    """Convierte un componente en [0, 1] a un entero entre 0 y 255"""
    acotado = min(1.0, max(0.0, valor))
    return int(round(acotado * 255))

def _validar_imagen(imagen):
    """Comprueba que la imagen sea una matriz rectangular no vacia de Vector3"""
    if not isinstance(imagen, (list, tuple)) or len(imagen) == 0:
        raise ValueError("La imagen debe tener al menos una fila")
    if not isinstance(imagen[0], (list, tuple)):
        raise TypeError("La fila 0 de la imagen debe ser una lista")
    if len(imagen[0]) == 0:
        raise ValueError("Las filas de la imagen no pueden estar vacias")
    ancho = len(imagen[0])
    for y, fila in enumerate(imagen):
        if not isinstance(fila, (list, tuple)):
            raise TypeError(f"La fila {y} de la imagen debe ser una lista")
        if len(fila) != ancho:
            raise ValueError("Todas las filas de la imagen deben tener el mismo ancho")
        for x, color in enumerate(fila):
            if not isinstance(color, Vector3):
                raise TypeError(f"El píxel ({x}, {y}) debe ser un Vector3")

def guardar_ppm(imagen, ruta):
    """Escribe la matriz de colores en un archivo de imagen formato PPM (P3)"""
    _validar_imagen(imagen)
    alto = len(imagen)
    ancho = len(imagen[0])
    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write("P3\n")
        archivo.write(f"{ancho} {alto}\n")
        archivo.write("255\n")
        for fila in imagen:
            valores_fila = []
            for color in fila:
                r = _canal_a_byte(color.x)
                g = _canal_a_byte(color.y)
                b = _canal_a_byte(color.z)
                valores_fila.append(f"{r} {g} {b}")
            archivo.write(" ".join(valores_fila) + "\n")