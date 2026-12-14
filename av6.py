import sympy as sp

# 1. Define los simbolos
x, y, C, D = sp.symbols('x y C D')

# 2. Funciones matematicas
funciones = {
    'x': x,
    'y': y,
    'D': D,
    'sin': sp.sin,
    'cos': sp.cos,
    'tan': sp.tan,
    'cot': sp.cot,
    'sec': sp.sec,
    'csc': sp.csc,
    'asin': sp.asin,
    'acos': sp.acos,
    'atan': sp.atan,
    'exp': sp.exp,
    'log': sp.log,
    'sqrt': sp.sqrt,
    'pi': sp.pi,
    'E': sp.E
}

try:
    # 3. Ingresa la ecuacion
    ecua = input("Ingresa una ecuacion diferencial: ")

    texto = ecua.replace(" ", "")
    texto = texto.replace("dy/dx", "D")

    if "=" not in texto:
        raise ValueError("Falta el signo =")

    ec = texto.split("=", 1)

    izquierda = sp.sympify(ec[0], locals=funciones)
    derecha = sp.sympify(ec[1], locals=funciones)

    # 4. Despeja la derivada
    ecuacion = izquierda - derecha
    despeje = sp.solve(ecuacion, D)

    if not despeje:
        print("No se pudo despejar la derivada")

    else:
        ld = sp.simplify(despeje[0])

        print("\nDerivada despejada:", ld)

        # 5. Separacion de variables
        separacion = sp.separatevars(
            ld, symbols=(x, y), dict=True
        )

        if separacion is None:
            print("La ecuacion no es separable")

        else:
            coeficiente = separacion.get('coeff', 1)

            partex = sp.simplify(
                separacion.get(x, 1) * coeficiente
            )

            partey = sp.simplify(
                separacion.get(y, 1)
            )

            print("\nSeparacion de variables:")
            print("Parte de x:", partex)
            print("Parte de y:", partey)

            if partex.has(y) or partey.has(x):
                print("La ecuacion no es separable")

            elif partey == 0:
                print("Solucion: y = C")

            else:
                # 6. Integra ambos lados
                integral1y = sp.integrate(1/partey, y)
                integral2x = sp.integrate(partex, x)

                print(
                    "\nIntegral respecto a y:",
                    integral1y
                )

                print(
                    "Integral respecto a x:",
                    integral2x
                )

                # 7. Ecuacion integrada
                ef = sp.Eq(
                    integral1y,
                    integral2x + C
                )

                print("\nEcuacion integrada:")
                print(ef)

                # 8. Despeja y
                solucion = sp.solve(ef, y)

                print("\nResultado final:")

                if solucion:
                    for resultado in solucion:
                        print("y =", resultado)
                else:
                    print("Solucion implicita:")
                    print(ef)

               

except Exception as error:
    print("\nNo se pudo resolver la ecuacion.")
    print("Error:", error)