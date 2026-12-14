import sympy as sp

x, y, C = sp.symbols('x y C')

ecuacion = "dy/dx = 3/4*x*y"
e = ecuacion.split("=")

a = e[0].strip()
b = e[1].strip()

if "dy/dx" in a:
    expr = sp.sympify(b)
else:
    expr = sp.sympify(a)

if expr.has(y):
    i1 = sp.integrate(1/y, y)
    i2 = sp.integrate(expr/y, x)
    resultado = sp.solve(i1 - i2 - C, y)
    print("y =", sp.simplify(resultado[0]))
else:
    resultado = sp.integrate(expr, x)
    print("y =", resultado, "+ C")