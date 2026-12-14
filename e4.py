import sympy as sp

x, y, C = sp.symbols('x y C')

ecuacion = "dy/dx = x/y"

funciones = {
    'x': x,
    'y': y,
    'sin': sp.sin,
    'cos': sp.cos,
    'tan': sp.tan,
    'exp': sp.exp,
    'log': sp.log,
    'sqrt': sp.sqrt,
    'pi': sp.pi,
    'E': sp.E
}

e = ecuacion.split("=")

a = e[0].strip()
b = e[1].strip()

if "dy/dx" in a:
    expr = sp.sympify(b, locals=funciones)
else:
    expr = sp.sympify(a, locals=funciones)

if expr.has(y):
    # Separar variables
    izquierda = sp.integrate(y, y)
    derecha = sp.integrate(
        sp.simplify(expr * y), x
    )

    # Obtener solucion
    resultado = sp.solve(
        izquierda - derecha - C, y
    )

    for solucion in resultado:
            print("y =", sp.simplify(solucion))
    
else:
    resultado = sp.integrate(expr, x)
    print("y =", sp.simplify(resultado + C))
    
