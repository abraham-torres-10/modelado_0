**Proyecto Final**

Integrantes: 
- Barajas Lascari Gael Alonso
- Ledesma Rodriguez Alexa 
- Madrigal Ronces Baruc Santiago
- Ramirez Espejel Arely
- Torres Trejo Abraham 

Lenguaje: Python 

Como compilar y ejecutar: En la terminal, desde la carpeta principal del proyecto ejecutar
python raytracer.py escenas/escena_compleja.json salida.ppm --trabajadores 1 
y cambiando el nombre de la escena y numero de trabajadores de acuerdo al proceso que se quiera realizar.

Y para la ejecución de las pruebas, desde la carpeta principal ejecutar;
python -m pytest -v

Extras implementados: Reflexión y figuras (triángulo, cilindro, cubo).


**REPORTE DE RENDIMIENTO**

Escena: escena_compleja.json

| Trabajadores | Primera ejecución | Segunda ejecuión | Tercera ejecución | Promedio |
|---|---|---|---|---|
| 1 trabajador | 2.761s | 2.766s | 2.752s | 2.759s |
| 2 trabajadores | 1.656s | 1.663s | 1.639s | 1.652s |
| 4 trabajadores | 0.963s | 0.960s | 0.958s | 0.960s |

Speedup:
S(p) = T(1)/T(p)

S(1) = 2.759/2.759 = 1

S(2) = 2.759/1.652 = 1.670

S(4) = 2.759/0.960 = 2.873

El speedup no puede ser igual al número de trabajadores, ya que, de acuerdo con la Ley de 
Amdhal, la parte secuencial siempre limitara la aceleración maxima que se pueda obtener. Por
lo que no importa cuantos trabajadores se agreguen, hay partes secuenciales que no se puede
dividir mas.
