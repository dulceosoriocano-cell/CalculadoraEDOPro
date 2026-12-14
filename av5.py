import sympy as sp

ecua = input("Ingresa una ecuación diferencial (dy/dx = ):")

x = sp.symbols('x')
y = sp.symbols('y')
C = sp.symbols('C')

ec = ecua.split("=")
ec1 = ec[0]
ec2 = ec[1]

ecy = ec1.split("/")
ecy1 = ecy[0]
ecy2 = ecy[1]

ld = sp.sympify(ec2, locals={
    'x': x,
    'y': y,
    'sin': sp.sin,
    'cos': sp.cos,
    'tan': sp.tan,
    'cot': sp.cot,
    'sec': sp.sec,
    'csc': sp.csc,
    'exp': sp.exp,
    'log': sp.log,
    'sqrt': sp.sqrt
})
separacion = sp.separatevars(ld, symbols=(x,y), dict=True)

if separacion is None:
    print("La ecuacion no es separable")

else:
    # Obtener las partes de x, y y la constante
    coeficiente = separacion.get('coeff', 1)
    partex = separacion.get(x, 1) * coeficiente
    partey = separacion.get(y, 1)

    # Verificar que realmente se puedan separar
    if partex.has(y) or partey.has(x):
        print("La ecuacion no es separable")

    elif partey == 0:
        print("No se puede dividir entre cero")

    else:
        # Integrar ambos lados
        integral1y = sp.integrate(1/partey, y)
        integral2x = sp.integrate(partex, x)
        if partey == sp.sin(y):
            integral1y = sp.log(sp.tan(y/2))

        # Formar ecuacion integrada
        ef = sp.Eq(integral1y, integral2x + C)

        # Despejar y
        solucion = sp.solve(ef, y)

        # Mostrar resultados
        print("Separacion de variables:")
        print("Parte de x:", partex)
        print("Parte de y:", partey)

        print("Integral respecto a y:", integral1y)
        print("Integral respecto a x:", integral2x)

        print("Ecuacion integrada:", ef)

        print("Resultado final:")

        if solucion:
            for s in solucion:
                print("y =", s)
        else:
            print("No se pudo despejar y explicitamente")
            print("Solucion implicita:", ef)