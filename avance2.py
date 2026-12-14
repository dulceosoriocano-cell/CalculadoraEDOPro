import sympy as sp

ecua = "dy/dx = 3*x**2*y**2"

x = sp.symbols('x')
y = sp.symbols('y')
C = sp.symbols('C')

ec = ecua.split("=")
ec1 = ec[0]
ec2 = ec[1]

ecy = ec1.split("/")
ecy1 = ecy[0]
ecy2 = ecy[1]

ld = sp.sympify(ec2)

separacion = sp.separatevars(ld, symbols = (x,y), dict = True)

partex = separacion[x]
partey = separacion[y]

integral1y = sp.integrate(1/partey, y)
integral2x = sp.integrate(partex, x)


ef = sp.Eq(integral1y, integral2x + C)

solucion = sp.solve(ef, y)

print("Resultado final:")
print("y =", solucion[0])