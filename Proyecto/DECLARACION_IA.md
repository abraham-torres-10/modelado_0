# Declaración de uso de Inteligencia Artificial

**Actividad:** Proyecto Final  
**Integrantes:**
- Barajas Lascari Gael Alonso
- Ledesma Rodriguez Alexa
- Madrigal Ronces Baruc Santiago
- Ramirez Espejel Arely
- Torres Trejo Abraham

**Fecha:** 7 de Diciembre de 2026

> Esta declaración es obligatoria en toda tarea, práctica y en el proyecto final.
> **No da ni quita puntos**: es un reporte adicional que se revisa aparte y se
> devuelve con comentarios. **No se evalúa cuánta IA usaron**, sino si pueden
> dar cuenta de lo que entregaron.

---

## 0. ¿Se usó IA en esta actividad?

- [ ] **No.** Firmen la última sección y terminen. Con eso queda completa.
- [X] **Sí.** Contesten los cinco puntos.

---

## 1. Herramienta(s) utilizada(s)

| Herramienta | Versión o modelo, si lo saben |
|---|---|
| Claude | Claude Opus 5.5 |
| Gemini | 4 Hydrogen |

> Cuenta también el autocompletado del editor (Copilot y similares). Si sólo
> fue eso, basta con decirlo en un renglón y seguir al punto 4.

---

## 2. Objetivo del uso

| Para qué la usamos | En qué parte del entregable |
|---|---|
| Entender como convertir la posicion (x, y) de cada pixel de la pantalla en un rayo que salga desde la camara hacia la escena en 3D. | `camara.py` |
| Saber por que salian puntos negros aleatorios sobre las figuras iluminadas y como evitar que un rayo choque consigo mismo al salir de una superficie. | `objeto.py`, `iluminacion.py` y `render.py` |
| Ver como dividir el renderizado de la imagen entre varios nucleos de la computadora para que no tardara tanto (`--trabajadores`). | `render.py` y `raytracer.py` |
| Sacar ideas de casos raros para las pruebas unitarias (por ejemplo, rayos que van paralelos a un plano o que apuntan al lado contrario). | `test/test_objeto.py` y `test/test_camara.py` |

---

## 3. Prompts principales

Textuales, tal como los escribieron. No los limpien ni los reescriban.

```
Hola bro, Estoy haciendo un raytracer en python desde cero sin usar librerias externas. Ya tengo mi clase Vector con producto punto y cruz, pero no entiendo bien como pasar las coordenadas (x, y) de un pixel de la imagen a un rayo en 3D usando la posicion de la camara, hacia donde mira y el fov. Me puedes explicar la matematica paso a paso?
```

```
Cuando genero la imagen de una esfera sobre un piso en mi raytracer me salen muchos puntitos negros por toda la esfera, aunque la luz le da directo. Por que pasa eso y como se arregla sin echar a perder las sombras?
```

```
Tengo dos loops anidados que recorren todos los pixeles de la imagen para calcular el color de cada rayo. Quiero usar varios nucleos con --trabajadores N en python. Me conviene usar hilos o procesos y como le hago para que no me marque error al pasar los objetos de la escena?
```

```

oye chat tengo una duda en rayo, rayo no normaliza la dirección. La guía lo exige para que t sea una distancia real. Sin eso, la comparación t < distancia_a_luz de las sombras sale mal. Lo comprobé: con dirección de longitud 10, la esfera da t = 0.4 en vez de 4.0.
esto es cierto no?
En caso de que si estaba mal el que construimos este esta bien?
```

```
ya acabe esfera con la fórmula cuadrática para ver si choca o no, checa si está bien que interseccion solo regrese t y ayudame a que plano quede bien y que ambos hereden de una clase Objeto, dame de una vez todos los atributos y metodos de Objeto, incluyendo el color
```

```

Ya hice y calcular_difuso y estoy en en_sombra buscando evitar el acne de sombra porque vi pueden ser un problema, y empece calcular_iluminacion para sumar luz ambiental y varias luces, checa mi lógica de sombras y dime si es correcta ayudame para no repetir el cálculo de Lambert entre calcular_difuso y calcular_iluminacion?
```

```
ya tengo en render lo de buscar la intersección más cercana y trazar el rayo por fila pero me falta lo de que para 1 trabajador corra secuencial y con más de 1 reparta las filas en procesos, ayudame a implementar bien multiprocessing
```

```
Para escena consideras necesario esto, en caso de que si son válidas esas funciones?

alidar números finitos en _numero().

Comprobar que cada luz y objeto sea un diccionario.

Comprobar que el tipo de objeto sea texto.

Exigir al menos una luz.

Confirmar que Plano normalice su vector normal.
```
---

## 4. Cómo se incorporó o se descartó lo obtenido

**Éste es el punto que más pesa.**

| Qué produjo la herramienta | ¿Aceptado, modificado o descartado? | Por qué | Dónde quedó (archivo / commit) |
|---|---|---|---|
| Formulas para calcular la direccion de cada rayo segun el ancho, alto y angulo de vision de la camara. | **Modificado** | El código que nos dio ponia el origen (0,0) de la imagen abajo a la izquierda y nos salia la imagen de cabeza; le cambiamos el signo en Y para que coincidiera con el formato `.ppm` (que empieza arriba a la izquierda). | `camara.py` |
| Confirmacion de que `Rayo` debe normalizar `direccion` y explicacion del desplazamiento con `epsilon` para evitar auto-sombras. | **Aceptado y adaptado** | Sin normalizar la direccion `t` salia escalado y fallaba `t < distancia_luz` en las sombras; ademas ajustamos `epsilon = 1e-4` porque con `1e-6` seguia saliendo ruido negro en las figuras. | `rayo.py` / `objeto.py` / `iluminacion.py` / `render.py` |
| Estructura de la clase padre `Objeto` con `interseccion`, `normal_en` y `color` para `Esfera` y `Plano`. | **Modificado** | Nos dio la base con `color`, pero despues le agregamos el atributo `reflexion` y mas figuras (`Triangulo`, `Cubo` y `Cilindro`) usando la misma interfaz. | `objeto.py` |
| Ejemplo para repartir el trabajo usando hilos (`threading`) y luego `multiprocessing.Pool` con funciones `lambda` por fila. | **Modificado** | Descartamos los hilos porque no aceleraban nada, y con `multiprocessing.Pool` las funciones `lambda` marcaban error al mandar datos entre procesos. Al final si usamos `multiprocessing.Pool`, pero sacando `_renderizar_bloque` como funcion normal arriba del archivo y repartiendo bloques de filas con `_dividir_filas`. | `render.py` |
| Código completo para leer los archivos `.json` de las escenas usando diccionarios directos. | **Descartado** | No quedaba con las clases de figuras y materiales que ya habiamos armado por separado en el equipo. | `escena.py` |
| Sugerencia de exigir al menos una luz en la escena al validar el archivo JSON. | **Descartado** | Aunque si aceptamos validar numeros finitos y diccionarios en `escena.py`, permitimos escenas con lista de luces vacia para que se puedan renderizar objetos iluminados solo con luz ambiental. | `escena.py` |

### 4.1 Si la usaron para el análisis: el contraste

Se les pidió intentarlo primero por su cuenta. Si lo hicieron así:

| | |
|---|---|
| ¿Qué encontró la herramienta que ustedes **no** habían notado? | Que al calcular la luz difusa y los rebotes de reflexion, si no normalizabamos bien la direccion del rayo reflejado y las normales antes del producto punto, los colores salian más oscuros de lo normal. |
| ¿Qué **no** encontró, que en este curso sí consideramos un problema? | Nos sugeria copiar y pegar el ciclo que busca choques con las figuras dentro de la funcion de sombras (`en_sombra`), en vez de reutilizar el mismo metodo `interseccion` que ya tenian los objetos, lo cual repetia mucho código innecesario. |

### 4.2 ¿Cómo verificaron que lo que incorporaron era correcto?

1. **Corriendo las pruebas unitarias:** Ejecutamos los archivos de la carpeta `Proyecto/test/` para comprobar que las cuentas basicas dieran lo esperado (por ejemplo, lanzar un rayo recto hacia una esfera a cierta distancia y verificar que la distancia del choque fuera exacta).
2. **Revisando las imagenes `.ppm` generadas:** Abrimos `salida_simple.ppm` y `salida_compleja.ppm` para ver a ojo que ya no salieran puntitos negros de ruido, que los reflejos apuntaran bien y que las sombras cayeran hacia el lado opuesto de la luz.
3. **Comparando tiempos y resultados con `--trabajadores`:** Corrimos `escena_compleja.json` con `1`, `2` y `4` trabajadores (anotado en `RENDIMIENTO.md`: 2.759s, 1.652s y 0.960s), revisando que la imagen final se viera igual pero tardara menos segundos.

---

## 5. Reflexión

### 5.1 ¿Qué limitación concreta observaron **en esta actividad**?

Cuando le pedimos ayuda para hacer el programa más rapido usando varios nucleos, primero nos sugirio usar hilos (`threading`), pero en Python los hilos no aceleran calculos matematicos pesados porque se van turnando de uno en uno; y cuando cambiamos a `multiprocessing.Pool`, nos dio ejemplos con funciones `lambda` que fallaban al intentar mandar los datos de la escena entre procesos. También varias veces asumia que el eje Y de la imagen iba hacia arriba en vez de hacia abajo, lo que hacia que los renders salieran invertidos hasta que lo corregimos a mano.

### 5.2 ¿Qué harían distinto la próxima vez?

Anotar desde el principio como definimos nuestros ejes (X, Y, Z), donde empieza el (0,0) de la imagen y que metodos tiene cada clase antes de pedirle ayuda a la IA, para no perder tiempo adaptando ejemplos que usan otras convenciones o que no encajan con la estructura de nuestros archivos y hacer la actividad con mas tiempo de anticipacion, para dedicarnos a comprender los problemas y resolverlos por nuestra cuenta.

---

## Firma

> Declaramos que entendemos y podemos explicar todo lo que entregamos,
> independientemente de las herramientas que hayamos utilizado.

| Nombre | Número de cuenta |
|---|---|
| Barajas Lascari Gael Alonso |323173441 |
| Ledesma Rodriguez Alexa |323156240 |
| Madrigal Ronces Baruc Santiago |323083595 |
| Ramirez Espejel Arely |323190776 |
| Torres Trejo Abraham |426007773 |
