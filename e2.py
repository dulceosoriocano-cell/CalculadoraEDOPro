import sympy as sp
ecuacion = "dy/dx = 5/3*x**2"
e = ecuacion.split("=")
e1 = e[0]
e2 = e[1]
ey = e1.split("/")
ey1 = ey[0]
ey2 = ey[1]

x = sp.symbols('x')
y = sp.symbols('y')

integral1 = sp.integrate(ey1,y)
integral2 = sp.integrate(e2,x)

eq = str(integral1).split("*")
print(eq[1],'=', integral2,'+ C')