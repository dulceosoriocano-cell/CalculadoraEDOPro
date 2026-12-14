import re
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
    'E': sp.E,
}


def normalizar_ecuacion(ecua):
    """Convierte entradas con 'dy/dx' o forma diferencial 'M*dx + N*dy = 0' a una forma con 'D'."""
    texto = ecua.replace(" ", "")
    if "=" not in texto:
        raise ValueError("Falta el signo =")

    izq, der = texto.split("=", 1)

    # Primero reemplaza 'dy/dx' para no confundirlo con diferenciales sueltos dx y dy
    izq = izq.replace("dy/dx", "D")
    der = der.replace("dy/dx", "D")

    tiene_dif_izq = bool(re.search(r'(?<![a-zA-Z0-9_])(dx|dy)(?![a-zA-Z0-9_])', izq))
    tiene_dif_der = bool(re.search(r'(?<![a-zA-Z0-9_])(dx|dy)(?![a-zA-Z0-9_])', der))

    if tiene_dif_izq or tiene_dif_der:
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

    return f"{izq} = {der}"


def resolver_separable(rhs, var_x, var_y, cte):
    """Intenta resolver dy/dx = rhs por separacion de variables."""
    print("\n" + "=" * 55)
    print("METODO: VARIABLES SEPARABLES")
    print("=" * 55)

    separacion = sp.separatevars(rhs, symbols=(var_x, var_y), dict=True)
    if separacion is None:
        print("No se pudo separar directamente en variables x e y.")
        return False

    coeficiente = separacion.get('coeff', 1)
    partex = sp.simplify(separacion.get(var_x, 1) * coeficiente)
    partey = sp.simplify(separacion.get(var_y, 1))

    if partex.has(var_y) or partey.has(var_x):
        print("No se logro separar completamente x e y.")
        return False

    print("\nSeparacion de variables:")
    print(f"Parte de {var_x}:", partex)
    print(f"Parte de {var_y}:", partey)

    if partey == 0:
        print(f"\nResultado final:\n  {var_y} = {cte}")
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
        print("\n" + "-" * 55)
        print("FORMA 1: Sustitucion u = y/x  (y = u*x)")
        print("-" * 55)
        var_indep = x
        f_u = sp.simplify(ld_expr.subs({x: 1, y: u}))
        rhs_u = sp.simplify((f_u - u) / x)
        texto_u = "y/x"
    else:
        print("\n" + "-" * 55)
        print("FORMA 2: Sustitucion u = x/y  (x = u*y)")
        print("-" * 55)
        var_indep = y
        dx_dy = sp.simplify(1 / ld_expr)
        if dx_dy.has(sp.zoo, sp.oo, sp.nan):
            print("No aplica dx/dy porque dy/dx = 0.")
            return False
        g_u = sp.simplify(dx_dy.subs({x: u, y: 1}))
        rhs_u = sp.simplify((g_u - u) / y)
        texto_u = "x/y"

    print(f"Ecuacion transformada du/d{var_indep} =", rhs_u)

    separacion = sp.separatevars(rhs_u, symbols=(var_indep, u), dict=True)
    if separacion is None:
        print("No se pudo separar en variables u y", var_indep)
        return False

    coeficiente = separacion.get('coeff', 1)
    parte_indep = sp.simplify(separacion.get(var_indep, 1) * coeficiente)
    parte_u = sp.simplify(separacion.get(u, 1))

    if parte_indep.has(u) or parte_u.has(var_indep):
        print("No se logro separar u y", var_indep)
        return False

    print(f"\nSeparacion de variables (u y {var_indep}):")
    print(f"Parte de {var_indep}:", parte_indep)
    print("Parte de u:", parte_u)

    if parte_u == 0:
        print("\nResultado final:")
        print(f"  {y} = {C}*{x}")
        return True

    integrando_u = sp.apart(1 / parte_u, u)
    integral_u = sp.integrate(integrando_u, u)
    integral_indep = sp.integrate(parte_indep, var_indep)

    print("\nIntegral respecto a u:", integral_u)
    print(f"Integral respecto a {var_indep}:", integral_indep)

    lado_izq = integral_indep
    lado_der_u = integral_u
    if lado_izq.could_extract_minus_sign():
        lado_izq = -lado_izq
        lado_der_u = -lado_der_u

    lado_derecho_str = formatear_sin_colapsar(lado_der_u, texto_u)

    print(f"\nResultado final (sustituyendo u = {texto_u} y separando por la igualdad):")
    print(f"  {lado_izq} = {lado_derecho_str} + {C}")
    return True


def resolver_homogenea_ambas(ld_expr):
    """Verifica homogeneidad y resuelve por u = y/x y por u = x/y."""
    print("\n" + "=" * 55)
    print("METODO: ECUACION HOMOGENEA (GRADO 0)")
    print("=" * 55)

    if not es_homogenea(ld_expr, x, y):
        print("La ecuacion no es homogenea de grado 0.")
        return False

    print("La ecuacion es homogenea (grado 0). Resolviendo por ambas sustituciones:")
    ok1 = resolver_caso_homogenea(ld_expr, 'y_sobre_x')
    ok2 = resolver_caso_homogenea(ld_expr, 'x_sobre_y')
    return ok1 or ok2


def ejecutar_resolucion(ld_expr, opcion_metodo):
    """Ejecuta variables separables, homogeneas, o ambos metodos segun la eleccion."""
    resuelto_alguna = False

    if opcion_metodo in ("1", "todos", "ambos", ""):
        res_sep = resolver_separable(ld_expr, x, y, C)
        res_hom = resolver_homogenea_ambas(ld_expr)
        resuelto_alguna = res_sep or res_hom

    elif opcion_metodo == "2":
        resuelto_alguna = resolver_separable(ld_expr, x, y, C)

    elif opcion_metodo == "3":
        resuelto_alguna = resolver_homogenea_ambas(ld_expr)

    else:
        raise ValueError("Opcion de metodo no valida. Usa 1, 2 o 3.")

    if not resuelto_alguna:
        print("\nNo se pudo resolver con el (los) metodo(s) seleccionado(s).")


try:
    # 3. Ingresa la ecuacion y el metodo deseado
    ecua = input("Ingresa una ecuacion diferencial: ")
    print("\nSelecciona el metodo:")
    print("  1 - Todos los metodos aplicables (variables separables y homogeneas)")
    print("  2 - Solo variables separables")
    print("  3 - Solo homogeneas (u = y/x y u = x/y)")
    opcion = input("Opcion [Enter para 1]: ").strip().lower()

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
        ejecutar_resolucion(ld, opcion)

except Exception as error:
    print("\nNo se pudo resolver la ecuacion.")
    print("Error:", error)