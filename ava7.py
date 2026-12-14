import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
)

# 1. Define los simbolos
x, y, u, C, D = sp.symbols('x y u C D')

transformaciones = standard_transformations + (implicit_multiplication_application,)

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


def normalizar_ecuacion(ecua):
    """Convierte entradas con 'dy/dx' o forma diferencial 'M*dx + N*dy = 0' a una forma con 'D'."""
    texto = ecua.replace(" ", "")
    if "=" not in texto:
        raise ValueError("Falta el signo =")

    izq, der = texto.split("=", 1)

    if "dx" in izq or "dy" in izq or "dx" in der or "dy" in der:
        dx, dy = sp.symbols('dx dy')
        local_diff = {**funciones, 'dx': dx, 'dy': dy}
        lado_izq = parse_expr(izq, local_dict=local_diff, transformations=transformaciones)
        lado_der = parse_expr(der, local_dict=local_diff, transformations=transformaciones)
        forma_dif = sp.expand(lado_izq - lado_der)

        coef_dx = sp.simplify(forma_dif.coeff(dx))
        coef_dy = sp.simplify(forma_dif.coeff(dy))

        remanente = sp.simplify(forma_dif - coef_dx * dx - coef_dy * dy)
        if remanente != 0 or coef_dy == 0:
            raise ValueError("No se pudo convertir la forma diferencial a dy/dx")

        pendiente = sp.simplify(-coef_dx / coef_dy)
        return f"D = ({sp.sstr(pendiente)})"

    izq = izq.replace("dy/dx", "D")
    der = der.replace("dy/dx", "D")
    return f"{izq} = {der}"


def resolver_separable(rhs, var_x, var_y, cte):
    """Intenta resolver dy/dx = rhs por separacion de variables."""
    separacion = sp.separatevars(rhs, symbols=(var_x, var_y), dict=True)
    if separacion is None:
        return False

    coeficiente = separacion.get('coeff', 1)
    partex = sp.simplify(separacion.get(var_x, 1) * coeficiente)
    partey = sp.simplify(separacion.get(var_y, 1))

    if partex.has(var_y) or partey.has(var_x):
        return False

    print("\nSeparacion de variables:")
    print(f"Parte de {var_x}:", partex)
    print(f"Parte de {var_y}:", partey)

    if partey == 0:
        print(f"Solucion: {var_y} = {cte}")
        return True

    integral_y = sp.integrate(1 / partey, var_y)
    integral_x = sp.integrate(partex, var_x)

    print(f"\nIntegral respecto a {var_y}:", integral_y)
    print(f"Integral respecto a {var_x}:", integral_x)

    print("\nResultado final (variables separadas por la igualdad):")
    print(f"  {integral_y} = {integral_x} + {cte}")
    return True


def es_homogenea(expr, var_x, var_y):
    """Verifica si f(x, y) es homogenea de grado 0: f(t*x, t*y) == f(x, y)."""
    t = sp.Symbol('t', positive=True, real=True)
    escalada = sp.simplify(expr.subs({var_x: t * var_x, var_y: t * var_y}))
    diferencia = sp.simplify(escalada - expr)
    return diferencia == 0


def formatear_sin_colapsar(expr_u, texto_u):
    """Reemplaza 'u' por 'y/x' o 'x/y' sin colapsar fracciones ni sacar denominador comun."""
    u_visual = sp.Symbol(texto_u)
    return str(expr_u.subs(u, u_visual))


def resolver_caso_homogenea(ld_expr, modo):
    """
    Resuelve la ecuacion homogenea dejando la integral de la variable independiente
    positiva a la izquierda y los terminos de u = y/x o x/y + C a la derecha.
    """
    if modo == 'y_sobre_x':
        print("\n" + "=" * 55)
        print("FORMA 1: Sustitucion u = y/x  (y = u*x)")
        print("=" * 55)
        var_indep = x
        f_u = sp.simplify(ld_expr.subs({x: 1, y: u}))
        rhs_u = sp.simplify((f_u - u) / x)
        texto_u = "y/x"
    else:
        print("\n" + "=" * 55)
        print("FORMA 2: Sustitucion u = x/y  (x = u*y)")
        print("=" * 55)
        var_indep = y
        dx_dy = sp.simplify(1 / ld_expr)
        if dx_dy.has(sp.zoo, sp.oo, sp.nan):
            print("No aplica dx/dy porque dy/dx = 0.")
            return
        g_u = sp.simplify(dx_dy.subs({x: u, y: 1}))
        rhs_u = sp.simplify((g_u - u) / y)
        texto_u = "x/y"

    print(f"Ecuacion transformada du/d{var_indep} =", rhs_u)

    separacion = sp.separatevars(rhs_u, symbols=(var_indep, u), dict=True)
    if separacion is None:
        print("No se pudo separar en variables u y", var_indep)
        return

    coeficiente = separacion.get('coeff', 1)
    parte_indep = sp.simplify(separacion.get(var_indep, 1) * coeficiente)
    parte_u = sp.simplify(separacion.get(u, 1))

    if parte_indep.has(u) or parte_u.has(var_indep):
        print("No se logro separar u y", var_indep)
        return

    print(f"\nSeparacion de variables (u y {var_indep}):")
    print(f"Parte de {var_indep}:", parte_indep)
    print("Parte de u:", parte_u)

    if parte_u == 0:
        print("\nResultado final:")
        print(f"  {y} = {C}*{x}")
        return

    integrando_u = sp.apart(1 / parte_u, u)
    integral_u = sp.integrate(integrando_u, u)
    integral_indep = sp.integrate(parte_indep, var_indep)

    print("\nIntegral respecto a u:", integral_u)
    print(f"Integral respecto a {var_indep}:", integral_indep)

    # Si integral_indep tiene signo negativo, multiplica ambos lados por -1
    lado_izq = integral_indep
    lado_der_u = integral_u
    if lado_izq.could_extract_minus_sign():
        lado_izq = -lado_izq
        lado_der_u = -lado_der_u

    lado_derecho_str = formatear_sin_colapsar(lado_der_u, texto_u)

    print(f"\nResultado final (sustituyendo u = {texto_u} y separando por la igualdad):")
    print(f"  {lado_izq} = {lado_derecho_str} + {C}")


def resolver_homogenea_ambas(ld_expr):
    """Verifica homogeneidad y resuelve por u = y/x y por u = x/y."""
    if not es_homogenea(ld_expr, x, y):
        return False

    print("\nLa ecuacion es homogenea (grado 0). Resolviendo por ambos metodos:")
    resolver_caso_homogenea(ld_expr, 'y_sobre_x')
    resolver_caso_homogenea(ld_expr, 'x_sobre_y')
    return True


try:
    # 3. Ingresa la ecuacion
    ecua = input("Ingresa una ecuacion diferencial: ")
    normalizada = normalizar_ecuacion(ecua)
    ec = normalizada.split("=", 1)

    izquierda = parse_expr(ec[0], local_dict=funciones, transformations=transformaciones)
    derecha = parse_expr(ec[1], local_dict=funciones, transformations=transformaciones)

    # 4. Despeja la derivada
    ecuacion = izquierda - derecha
    despeje = sp.solve(ecuacion, D)

    if not despeje:
        print("No se pudo despejar la derivada")
    else:
        ld = sp.simplify(despeje[0])
        print("\nDerivada despejada dy/dx =", ld)

        # 5. Intenta primero separacion de variables
        if not resolver_separable(ld, x, y, C):
            print("\nNo es separable directamente; probando metodo de homogeneas...")
            if not resolver_homogenea_ambas(ld):
                print("La ecuacion no es separable ni homogenea de grado 0.")

except Exception as error:
    print("\nNo se pudo resolver la ecuacion.")
    print("Error:", error)