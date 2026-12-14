# CalcEDO Pro

Aplicación de escritorio en **Python** con interfaz gráfica **Tkinter**, cálculo simbólico con **SymPy**, cálculo numérico con **NumPy** y gráficas técnicas con **Matplotlib** para evaluar expresiones matemáticas, resolver ecuaciones diferenciales ordinarias (EDOs) con procedimiento paso a paso y graficar funciones o campos de direcciones.

---

## Características principales

* **Dos modos de trabajo:**
  * **Calculadora Normal:** simplifica, expande y factoriza expresiones simbólicas, calcula valores decimales aproximados (12 dígitos) y obtiene derivada ($\frac{d}{dx}$) e integral indefinida ($\int dx$) cuando la expresión depende de `x`.
  * **Calculadora EDO / Integrales:** resuelve ecuaciones diferenciales ordinarias mostrando el desarrollo paso a paso, despejando `y` de forma explícita cuando es posible y generando la gráfica de la EDO.
* **Métodos de resolución para EDOs:**
  * **Variables separables:** separa factores en `x` e `y`, integra ambos lados y muestra la solución general.
  * **Homogéneas (grado 0):** comprueba $f(tx, ty) = f(x, y)$ y resuelve mediante las sustituciones $u = y/x$ y $u = x/y$.
  * **Resolución general avanzada (`dsolve`):** cubre ecuaciones lineales, Bernoulli, exactas y otros casos soportados por SymPy, además de servir como respaldo cuando un método específico no aplica.
* **Formatos de entrada aceptados en EDO:**
  * Forma explícita o implícita con `dy/dx` o `y'` (ejemplo: `dy/dx = 4 - 2*x`).
  * Forma diferencial con `dx` y `dy` (ejemplo: `dy = dx + 5*y - 8` o `M*dx + N*dy = 0`).
* **Teclado en pantalla y ventanas auxiliares:**
  * Entrada mediante botones para variables, diferenciales, funciones (`sin`, `cos`, `tan`, `cot`, `sec`, `csc`, `asin`, `acos`, `atan`, `exp`, `log`, `sqrt`), números y operadores (`^` o `**`).
  * Ventana de **Ejemplos Resueltos** para cargar y ejecutar casos de prueba con un clic.
  * Ventana de **Guía de Usuario** y botón para **Copiar procedimiento** al portapapeles.
  * **Graficador estilo *blueprint* técnico** con barra de navegación de Matplotlib (zoom, paneo y guardado de imagen).

---

## Requisitos e instalación

Asegúrate de tener **Python 3.9+** instalado (`tkinter` viene incluido en la mayoría de las instalaciones estándar de Python en Windows y Linux; en macOS o algunas distribuciones Linux puede requerir `python3-tk`).

Instala las dependencias necesarias:

```bash
pip install numpy sympy matplotlib
```

---

## Ejecución

Guarda el código principal (por ejemplo como `main.py`) y ejecútalo desde terminal o desde tu IDE:

```bash
python main.py
```

---

## Ejemplos rápidos de uso

* **Variable separable:** `dy/dx = 3*x**2 / y`
* **Homogénea:** `dy/dx = x / y`
* **Forma diferencial:** `dy = dx + 5*y - 8`
* **Expresión en Calculadora Normal:** `sin(x)**2 + cos(x)**2` o `(x**2 - 4)/(x - 2)`

---

## Notas técnicas

* Las potencias pueden ingresarse con `^` o `**`; el parser las normaliza automáticamente a `**`.
* En el modo **Calculadora Normal** no se debe usar el signo `=`.
* En la pestaña **Gráfica de la Ecuación**, la vista de EDO muestra el campo de pendientes y, cuando es posible despejar `y` de forma explícita, traza curvas de la familia de soluciones para distintos valores de la constante `C`.