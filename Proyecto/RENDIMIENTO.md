**REPORTE DE RENDIMIENTO**

Escena: escena_compleja.json

| Trabajadores | Primera ejecución | Segunda ejecuión | Tercera ejecución | Promedio |
|---|---|---|---|---|
| 1 trabajador | 1.440s | 1.439s | 1.430s | 1.436s |
| 2 trabajadores | 0.852s | 0.849s | 0.878s | 0.859s |
| 4 trabajadores | 0.568s | 0.532s | 0.538s | 0.546s |

Speedup:
S(p) = T(1)/T(p)

S(1) = 1.436/1.436 = 1
S(2) = 1.436/0.859 = 1.671
S(4) = 1.436/0.546 = 2.630

El speedup no puede ser igual al número de trabajadores, ya que, de acuerdo con la Ley de 
Amdhal, la parte secuencial siempre limitara la aceleración maxima que se pueda obtener. Por
lo que no importa cuantos trabajadores se agreguen, hay partes secuenciales que no se puede
dividir mas.