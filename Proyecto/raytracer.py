import argparse
import sys

from escena import Escena, ErrorEscena
from render import renderizar, guardar_ppm


def _entero_positivo(texto):
    """Valida que el argumento de --trabajadores sea un entero mayor o igual a 1."""
    try:
        valor = int(texto)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{texto}' no es un número entero válido.")

    if valor < 1:
        raise argparse.ArgumentTypeError("el número de trabajadores debe ser al menos 1.")

    return valor


def construir_parser():
    """Define los argumentos que el programa recibe desde la terminal."""
    parser = argparse.ArgumentParser(
        prog="raytracer.py",
        description="Genera una imagen PPM a partir de un archivo de escena JSON.",
    )
    parser.add_argument(
        "escena",
        help="Ruta del archivo JSON con la descripción de la escena.",
    )
    parser.add_argument(
        "salida",
        help="Ruta del archivo PPM donde se guardará la imagen generada.",
    )
    parser.add_argument(
        "--trabajadores",
        type=_entero_positivo,
        default=1,
        help="Número de procesos trabajadores para el render (por defecto: 1).",
    )
    return parser


def ejecutar(argv=None):
    """Ejecuta el flujo completo del programa. Devuelve 0 si tuvo éxito o 1 si ocurrió un error."""
    parser = construir_parser()
    argumentos = parser.parse_args(argv)
                    
    # Cargamos y validamos la escena desde el archivo JSON
    try:
        escena = Escena.cargar_desde_archivo(argumentos.escena)
    except ErrorEscena as error:
        print(f"Error en la escena: {error}", file=sys.stderr)
        return 1

    # Calculamos la imagen de manera secuencial (1) o en paralelo (> 1)
    try:
        imagen = renderizar(escena, trabajadores=argumentos.trabajadores)
    except (ValueError, TypeError) as error:
        print(f"Error durante el render: {error}", file=sys.stderr)
        return 1

    # Guardamos el resultado en formato PPM
    try:
        guardar_ppm(imagen, argumentos.salida)
    except OSError as error:
        print(
            f"Error al escribir el archivo de salida '{argumentos.salida}': {error}",
            file=sys.stderr,
        )
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(ejecutar())
