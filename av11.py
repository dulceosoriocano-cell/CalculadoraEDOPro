import contextlib
import io
import re
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

import numpy as np
import sympy as sp
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
from sympy.parsing.sympy_parser import (
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

# =====================================================================
# 1. LÓGICA MATEMÁTICA AVANZADA (SYMPY)
# =====================================================================
x, y, u, C, D = sp.symbols("x y u C D")

transformaciones = standard_transformations + (implicit_multiplication_application,)

funciones = {
    "x": x,
    "y": y,
    "u": u,
    "C": C,
    "D": D,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "cot": sp.cot,
    "sec": sp.sec,
    "csc": sp.csc,
    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
    "sinh": sp.sinh,
    "cosh": sp.cosh,
    "tanh": sp.tanh,
    "exp": sp.exp,
    "log": sp.log,
    "ln": sp.log,
    "sqrt": sp.sqrt,
    "abs": sp.Abs,
    "pi": sp.pi,
    "E": sp.E,
    "e": sp.E,
}

# Catálogo oficial de ejemplos resueltos
EJEMPLOS_RESUELTOS = {
    "Programa 1": "dy/dx = 4-2*x",
    "Programa 2": "dy/dx = 3*x**2/y",
    "Programa 3": "dy/dx = x*(y**2 + 1)",
    "Programa 4": "dy/dx = x/y",
    "Programa 5": "dy/dx = 2*x/y",
}


def limpiar_sintaxis_usuario(texto):
    """Normaliza notaciones comunes como y', ^, ln, e^x antes de parsear."""
    limpio = texto.strip()
    limpio = limpio.replace("^", "**")
    limpio = re.sub(r"\by\s*'\s*", "D", limpio)
    return limpio


def normalizar_ecuacion(ecua):
    """Convierte entradas con 'dy/dx', y' o forma diferencial 'M*dx + N*dy = 0' a una forma con 'D'."""
    texto = limpiar_sintaxis_usuario(ecua).replace(" ", "")
    if "=" not in texto:
        raise ValueError("Falta el signo '=' en la ecuación.")

    izq, der = texto.split("=", 1)

    izq = izq.replace("dy/dx", "D")
    der = der.replace("dy/dx", "D")

    tiene_dif_izq = bool(re.search(r"(?<![a-zA-Z0-9_])(dx|dy)(?![a-zA-Z0-9_])", izq))
    tiene_dif_der = bool(re.search(r"(?<![a-zA-Z0-9_])(dx|dy)(?![a-zA-Z0-9_])", der))

    if tiene_dif_izq or tiene_dif_der:
        dx, dy = sp.symbols("dx dy")
        local_diff = {**funciones, "dx": dx, "dy": dy}
        lado_izq = parse_expr(izq, local_dict=local_diff, transformations=transformaciones)
        lado_der = parse_expr(der, local_dict=local_diff, transformations=transformaciones)
        forma_dif = sp.expand(lado_izq - lado_der)

        coef_dx = sp.simplify(forma_dif.coeff(dx))
        coef_dy = sp.simplify(forma_dif.coeff(dy))

        remanente = sp.simplify(forma_dif - coef_dx * dx - coef_dy * dy)
        if remanente != 0:
            # Si hay diferencial presente y términos libres de dx/dy, los asocia a dx
            if (coef_dx != 0 or coef_dy != 0) and not remanente.has(dx, dy):
                coef_dx = sp.simplify(coef_dx + remanente)
                remanente = 0
            else:
                raise ValueError("No se pudo convertir la forma diferencial a dy/dx.")

        if coef_dy == 0:
            raise ValueError("No se pudo convertir la forma diferencial a dy/dx.")

        pendiente = sp.simplify(-coef_dx / coef_dy)
        return f"D = ({sp.sstr(pendiente)})"

    return f"{izq} = {der}"


def intentar_explicitar_y(solucion_eq):
    """Intenta despejar y de forma explícita a partir de una ecuación o solución de SymPy."""
    if solucion_eq is None:
        return []
    try:
        if isinstance(solucion_eq, list):
            explicitas = []
            for item in solucion_eq:
                explicitas.extend(intentar_explicitar_y(item))
            return explicitas

        if isinstance(solucion_eq, sp.Equality):
            if solucion_eq.lhs == y and not solucion_eq.rhs.has(y):
                return [sp.simplify(solucion_eq.rhs)]
            if solucion_eq.rhs == y and not solucion_eq.lhs.has(y):
                return [sp.simplify(solucion_eq.lhs)]
            despejes = sp.solve(solucion_eq, y, dict=False)
            candidatos = []
            for cand in despejes:
                if not cand.has(y):
                    candidatos.append(sp.simplify(cand))
            return candidatos
    except Exception:
        pass
    return []


def resolver_separable(rhs, var_x, var_y, cte):
    """Intenta resolver dy/dx = rhs por separación de variables."""
    print("\n" + "═" * 60)
    print("  MÉTODO 1: VARIABLES SEPARABLES")
    print("═" * 60)

    separacion = sp.separatevars(rhs, symbols=(var_x, var_y), dict=True)
    if separacion is None:
        print("✖ No se pudo separar directamente en variables x e y.")
        return False, None

    coeficiente = separacion.get("coeff", 1)
    partex = sp.simplify(separacion.get(var_x, 1) * coeficiente)
    partey = sp.simplify(separacion.get(var_y, 1))

    if partex.has(var_y) or partey.has(var_x):
        print("✖ No se logró separar completamente x e y.")
        return False, None

    print("\n[Paso 1] Separación de factores:")
    print(f"   • Parte de {var_x}:  g(x) = {partex}")
    print(f"   • Parte de {var_y}:  h(y) = {partey}")

    if partey == 0:
        eq = sp.Eq(var_y, cte)
        print(f"\n[Resultado Final]\n   {var_y} = {cte}")
        return True, eq

    integral_y = sp.integrate(1 / partey, var_y)
    integral_x = sp.integrate(partex, var_x)

    print("\n[Paso 2] Integración en ambos lados:")
    print(f"   • ∫ (1 / ({partey})) d{var_y}  =  {integral_y}")
    print(f"   • ∫ ({partex}) d{var_x}        =  {integral_x}")

    eq_impl = sp.Eq(integral_y, integral_x + cte)
    print("\n[Resultado Final] (Variables separadas por la igualdad):")
    print(f"   {integral_y} = {integral_x} + {cte}")

    explicitas = intentar_explicitar_y(eq_impl)
    if explicitas:
        print("\n[Forma Explícita Despejada para y]")
        for idx, expr_y in enumerate(explicitas, 1):
            print(f"   • y_{idx}(x) = {expr_y}")

    return True, eq_impl


def es_homogenea(expr, var_x, var_y):
    """Verifica si f(x, y) es homogénea de grado 0: f(t*x, t*y) == f(x, y)."""
    t = sp.Symbol("t", positive=True, real=True)
    escalada = sp.simplify(expr.subs({var_x: t * var_x, var_y: t * var_y}))
    diferencia = sp.simplify(escalada - expr)
    return diferencia == 0


def formatear_sin_colapsar(expr_u, texto_u):
    """Reemplaza 'u' por 'y/x' o 'x/y' sin colapsar fracciones ni sacar denominador común."""
    u_visual = sp.Symbol(texto_u)
    return str(expr_u.subs(u, u_visual))


def resolver_caso_homogenea(ld_expr, modo):
    """Resuelve la ecuación homogénea por sustitución u = y/x o u = x/y."""
    if modo == "y_sobre_x":
        print("\n" + "─" * 60)
        print("  OPCIÓN A: Sustitución u = y/x   (y = u·x)")
        print("─" * 60)
        var_indep = x
        f_u = sp.simplify(ld_expr.subs({x: 1, y: u}))
        rhs_u = sp.simplify((f_u - u) / x)
        texto_u = "y/x"
    else:
        print("\n" + "─" * 60)
        print("  OPCIÓN B: Sustitución u = x/y   (x = u·y)")
        print("─" * 60)
        var_indep = y
        dx_dy = sp.simplify(1 / ld_expr)
        if dx_dy.has(sp.zoo, sp.oo, sp.nan):
            print("✖ No aplica dx/dy porque dy/dx = 0.")
            return False, None
        g_u = sp.simplify(dx_dy.subs({x: u, y: 1}))
        rhs_u = sp.simplify((g_u - u) / y)
        texto_u = "x/y"

    print(f"[Paso 1] Ecuación transformada:  du/d{var_indep} = {rhs_u}")

    separacion = sp.separatevars(rhs_u, symbols=(var_indep, u), dict=True)
    if separacion is None:
        print(f"✖ No se pudo separar en variables u y {var_indep}.")
        return False, None

    coeficiente = separacion.get("coeff", 1)
    parte_indep = sp.simplify(separacion.get(var_indep, 1) * coeficiente)
    parte_u = sp.simplify(separacion.get(u, 1))

    if parte_indep.has(u) or parte_u.has(var_indep):
        print(f"✖ No se logró separar u y {var_indep}.")
        return False, None

    print(f"\n[Paso 2] Separación de variables (u y {var_indep}):")
    print(f"   • Parte de {var_indep}:  {parte_indep}")
    print(f"   • Parte de u:  {parte_u}")

    if parte_u == 0:
        print(f"\n[Resultado Final]\n   {y} = {C}*{x}")
        return True, sp.Eq(y, C * x)

    integrando_u = sp.apart(1 / parte_u, u)
    integral_u = sp.integrate(integrando_u, u)
    integral_indep = sp.integrate(parte_indep, var_indep)

    print("\n[Paso 3] Integración:")
    print(f"   • Integral respecto a u:          {integral_u}")
    print(f"   • Integral respecto a {var_indep}:          {integral_indep}")

    lado_izq = integral_indep
    lado_der_u = integral_u
    if lado_izq.could_extract_minus_sign():
        lado_izq = -lado_izq
        lado_der_u = -lado_der_u

    lado_derecho_str = formatear_sin_colapsar(lado_der_u, texto_u)

    print(f"\n[Resultado Final] (Sustituyendo u = {texto_u}):")
    print(f"   {lado_izq} = {lado_derecho_str} + {C}")

    sub_real = y / x if modo == "y_sobre_x" else x / y
    eq_simbolica = sp.Eq(lado_izq, lado_der_u.subs(u, sub_real) + C)

    explicitas = intentar_explicitar_y(eq_simbolica)
    if explicitas:
        print("\n[Forma Explícita Despejada para y]")
        for idx, expr_y in enumerate(explicitas, 1):
            print(f"   • y_{idx}(x) = {expr_y}")

    return True, eq_simbolica


def resolver_homogenea_ambas(ld_expr):
    """Verifica homogeneidad y resuelve por u = y/x y por u = x/y."""
    print("\n" + "═" * 60)
    print("  MÉTODO 2: ECUACIÓN HOMOGÉNEA (GRADO 0)")
    print("═" * 60)

    if not es_homogenea(ld_expr, x, y):
        print("✖ La ecuación NO es homogénea de grado 0 (f(tx, ty) ≠ f(x, y)).")
        return False, None

    print("✔ Verificado: f(tx, ty) = f(x, y). La ecuación es homogénea de grado 0.")
    ok1, eq1 = resolver_caso_homogenea(ld_expr, "y_sobre_x")
    ok2, eq2 = resolver_caso_homogenea(ld_expr, "x_sobre_y")
    return (ok1 or ok2), (eq1 if ok1 else eq2)


def resolver_con_sympy_dsolve(ld_expr):
    """Resuelve de forma general con SymPy dsolve (lineales, Bernoulli, exactas, etc.)."""
    print("\n" + "═" * 60)
    print("  MÉTODO 3: SOLUCIÓN GENERAL AVANZADA (SYMPY dsolve)")
    print("═" * 60)

    y_func = sp.Function("y")(x)
    rhs_func = ld_expr.subs(y, y_func)
    edo_sym = sp.Eq(sp.Derivative(y_func, x), rhs_func)

    try:
        tipos = sp.classify_ode(edo_sym, y_func)
        if tipos:
            print(f"• Clases identificadas : {', '.join(tipos[:5])}")
    except Exception:
        pass

    try:
        sol_raw = sp.dsolve(edo_sym, y_func)
    except Exception as exc:
        print(f"✖ dsolve no encontró forma cerrada: {exc}")
        return False, None

    sol_norm = sol_raw.subs({y_func: y, sp.Symbol("C1"): C})
    print(f"• Solución general     : {sol_norm.lhs} = {sol_norm.rhs}")

    explicitas = intentar_explicitar_y(sol_norm)
    if explicitas:
        for idx, expr_y in enumerate(explicitas, 1):
            print(f"• Forma explícita y_{idx}   : {expr_y}")

    return True, sol_norm


def ejecutar_resolucion(ld_expr, opcion_metodo):
    """Ejecuta variables separables, homogéneas, o todos los métodos disponibles."""
    resuelto_alguna = False
    solucion_eq = None

    if opcion_metodo in ("1", "todos", "ambos", ""):
        res_sep, eq_sep = resolver_separable(ld_expr, x, y, C)
        res_hom, eq_hom = resolver_homogenea_ambas(ld_expr)
        res_gen, eq_gen = resolver_con_sympy_dsolve(ld_expr)
        resuelto_alguna = res_sep or res_hom or res_gen
        solucion_eq = eq_sep if res_sep else (eq_hom if res_hom else eq_gen)
    elif opcion_metodo == "2":
        resuelto_alguna, solucion_eq = resolver_separable(ld_expr, x, y, C)
        if not resuelto_alguna:
            print("\nℹ Intentando solución general con dsolve como respaldo...")
            resuelto_alguna, solucion_eq = resolver_con_sympy_dsolve(ld_expr)
    elif opcion_metodo == "3":
        resuelto_alguna, solucion_eq = resolver_homogenea_ambas(ld_expr)
        if not resuelto_alguna:
            print("\nℹ Intentando solución general con dsolve como respaldo...")
            resuelto_alguna, solucion_eq = resolver_con_sympy_dsolve(ld_expr)
    else:
        raise ValueError("Opción de método no válida.")

    if not resuelto_alguna:
        print("\n⚠ No se pudo resolver la ecuación con el método seleccionado.")

    return resuelto_alguna, solucion_eq


def resolver_edo_con_procedimiento(ecua, opcion_metodo):
    """Ejecuta la resolución completa y devuelve (texto_procedimiento, ld_expr, solucion_eq)."""
    buffer = io.StringIO()
    ld = None
    solucion_eq = None

    with contextlib.redirect_stdout(buffer):
        normalizada = normalizar_ecuacion(ecua)
        ec = normalizada.split("=", 1)

        izquierda = parse_expr(ec[0], local_dict=funciones, transformations=transformaciones)
        derecha = parse_expr(ec[1], local_dict=funciones, transformations=transformaciones)

        ecuacion = izquierda - derecha
        despeje = sp.solve(ecuacion, D)

        if not despeje:
            print("✖ No se pudo despejar la derivada dy/dx.")
        else:
            ld = sp.simplify(despeje[0])
            print(f"• Ecuación normalizada : {normalizada}")
            print(f"• Derivada despejada   : dy/dx = {ld}")
            _, solucion_eq = ejecutar_resolucion(ld, opcion_metodo)

    return buffer.getvalue(), ld, solucion_eq


def evaluar_calculadora_normal(expr_texto):
    """Evalúa expresiones algebraicas y numéricas a su máxima expresión."""
    texto = limpiar_sintaxis_usuario(expr_texto)
    if not texto:
        raise ValueError("Ingresa una expresión utilizando los botones.")

    if "=" in texto:
        raise ValueError(
            "En el modo Calculadora Normal no uses '='. Cambia a modo EDO si deseas resolver ecuaciones."
        )

    expr = parse_expr(texto, local_dict=funciones, transformations=transformaciones)
    simplificada = sp.simplify(expr)
    expandida = sp.expand(expr)
    factorizada = sp.factor(expr)

    salida = [
        "═" * 60,
        "  CALCULADORA NORMAL — EVALUACIÓN COMPLETA",
        "═" * 60,
        f"• Expresión ingresada    : {texto}",
        f"• Forma simbólica exacta : {simplificada}",
    ]
    if expandida != simplificada:
        salida.append(f"• Forma expandida        : {expandida}")
    if factorizada != simplificada and factorizada != expandida:
        salida.append(f"• Forma factorizada      : {factorizada}")

    if not simplificada.free_symbols:
        aprox = sp.N(simplificada, 12)
        salida.append(f"• Valor decimal (12 díg) : {aprox}")
    elif simplificada.free_symbols == {x}:
        derivada_x = sp.simplify(sp.diff(simplificada, x))
        integral_x = sp.integrate(simplificada, x)
        salida.append(f"• Derivada d/dx          : {derivada_x}")
        salida.append(f"• Integral ∫ dx          : {integral_x} + C")

    return "\n".join(salida), simplificada


# =====================================================================
# 2. INTERFAZ GRÁFICA EN TKINTER (AZUL Y VERDE + EJEMPLOS RESUELTOS)
# =====================================================================
class CalculadoraApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CalcEDO Pro • Calculadora Matemática, EDOs y Gráficas")
        self.root.geometry("1160x810")
        self.root.minsize(980, 700)

        # Paleta Azules y Verdes
        self.c_bg_app = "#ebf3f5"
        self.c_header_bg = "#0b3954"
        self.c_card_bg = "#ffffff"
        self.c_border = "#b8d4d8"
        self.c_blue_primary = "#0284c7"
        self.c_blue_dark = "#0369a1"
        self.c_blue_soft = "#e0f2fe"
        self.c_blue_text = "#0c4a6e"
        self.c_green_primary = "#0d9488"
        self.c_green_dark = "#0f766e"
        self.c_green_soft = "#ccfbf1"
        self.c_green_text = "#115e59"
        self.c_terminal_bg = "#071e26"
        self.c_text_main = "#0f172a"

        self.modo_var = tk.StringVar(value="edo")
        self.metodo_var = tk.StringVar(value="2")

        self._configurar_estilos()
        self._construir_ui()
        self._actualizar_visibilidad_modo()
        self._mostrar_mensaje_grafica(
            "Sin gráfica generada aún",
            "Ingresa una función o ecuación diferencial con los botones y pulsa 'Resolver y Graficar'.",
        )

    def _configurar_estilos(self):
        style = ttk.Style()
        style.theme_use("clam")

        self.root.configure(bg=self.c_bg_app)
        style.configure("Work.TNotebook", background=self.c_card_bg, borderwidth=0)
        style.configure(
            "Work.TNotebook.Tab",
            font=("Segoe UI", 10, "bold"),
            padding=[14, 6],
            background="#e0f2fe",
            foreground="#0c4a6e",
        )
        style.map(
            "Work.TNotebook.Tab",
            background=[("selected", "#0d9488")],
            foreground=[("selected", "#ffffff")],
        )

    def _construir_ui(self):
        # Encabezado superior
        header = tk.Frame(self.root, bg=self.c_header_bg, padx=18, pady=12)
        header.pack(fill="x")

        title_box = tk.Frame(header, bg=self.c_header_bg)
        title_box.pack(side="left")

        tk.Label(
            title_box,
            text="CalcEDO Pro",
            bg=self.c_header_bg,
            fg="#34d399",
            font=("Segoe UI", 17, "bold"),
        ).pack(side="left")

        tk.Label(
            title_box,
            text="  |  Calculadora Simbólica, EDOs y Graficador",
            bg=self.c_header_bg,
            fg="#e0f2fe",
            font=("Segoe UI", 12),
        ).pack(side="left", pady=(2, 0))

        # Botones superiores derechos: Guía de Usuario y Ejemplos Resueltos
        btn_guia = tk.Button(
            header,
            text="📘  Guía de Usuario",
            bg=self.c_green_primary,
            fg="white",
            activebackground=self.c_green_dark,
            activeforeground="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2",
            command=self.abrir_guia,
        )
        btn_guia.pack(side="right", padx=(8, 0))

        btn_ejemplos = tk.Button(
            header,
            text="📚  Ejemplos Resueltos",
            bg=self.c_blue_primary,
            fg="white",
            activebackground=self.c_blue_dark,
            activeforeground="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2",
            command=self.abrir_ejemplos_resueltos,
        )
        btn_ejemplos.pack(side="right")

        tk.Frame(self.root, bg="#10b981", height=3).pack(fill="x")

        # Barra de modo y método
        mode_card = tk.Frame(
            self.root,
            bg=self.c_card_bg,
            highlightbackground=self.c_border,
            highlightthickness=1,
            padx=14,
            pady=10,
        )
        mode_card.pack(fill="x", padx=16, pady=(12, 8))

        tk.Label(
            mode_card,
            text="MODO:",
            bg=self.c_card_bg,
            fg=self.c_blue_text,
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left", padx=(0, 8))

        self.btn_modo_normal = tk.Button(
            mode_card,
            text="Calculadora Normal",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
            command=lambda: self.cambiar_modo("normal"),
        )
        self.btn_modo_normal.pack(side="left", padx=(0, 8))

        self.btn_modo_edo = tk.Button(
            mode_card,
            text="Calculadora EDO / Integrales",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
            command=lambda: self.cambiar_modo("edo"),
        )
        self.btn_modo_edo.pack(side="left")

        self.panel_metodo = tk.Frame(
            mode_card,
            bg=self.c_green_soft,
            highlightbackground="#5eead4",
            highlightthickness=1,
            padx=10,
            pady=4,
        )
        self.panel_metodo.pack(side="right")

        tk.Label(
            self.panel_metodo,
            text="Método EDO:",
            bg=self.c_green_soft,
            fg=self.c_green_text,
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left", padx=(0, 6))

        for texto_rb, val_rb in [
            ("Variables Separables", "2"),
            ("Homogéneas", "3"),
            ("Ambos", "1"),
        ]:
            rb = tk.Radiobutton(
                self.panel_metodo,
                text=texto_rb,
                variable=self.metodo_var,
                value=val_rb,
                bg=self.c_green_soft,
                fg=self.c_green_text,
                activebackground=self.c_green_soft,
                activeforeground=self.c_blue_text,
                selectcolor="#ffffff",
                font=("Segoe UI", 9, "bold"),
                cursor="hand2",
                command=self._al_cambiar_metodo,
            )
            rb.pack(side="left", padx=4)

        # Entrada bloqueada al teclado físico
        input_card = tk.Frame(
            self.root,
            bg=self.c_card_bg,
            highlightbackground=self.c_border,
            highlightthickness=1,
            padx=14,
            pady=10,
        )
        input_card.pack(fill="x", padx=16, pady=(0, 10))

        top_input_info = tk.Frame(input_card, bg=self.c_card_bg)
        top_input_info.pack(fill="x", pady=(0, 5))

        self.lbl_entrada = tk.Label(
            top_input_info,
            text="Ecuación diferencial:",
            bg=self.c_card_bg,
            fg=self.c_blue_text,
            font=("Segoe UI", 10, "bold"),
        )
        self.lbl_entrada.pack(side="left")

        self.badge_estado = tk.Label(
            top_input_info,
            text="🔒 Entrada exclusiva mediante botones",
            bg=self.c_blue_soft,
            fg=self.c_blue_text,
            font=("Segoe UI", 8, "bold"),
            padx=8,
            pady=2,
        )
        self.badge_estado.pack(side="right")

        entrada_row = tk.Frame(input_card, bg=self.c_card_bg)
        entrada_row.pack(fill="x")

        self.entrada = tk.Entry(
            entrada_row,
            font=("Consolas", 15, "bold"),
            relief="solid",
            bd=1,
            readonlybackground="#f0fdf4",
            fg="#064e3b",
            state="readonly",
        )
        self.entrada.pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 10))
        self.entrada.bind("<Key>", lambda _e: "break")

        btn_calcular = tk.Button(
            entrada_row,
            text="▶  Resolver y Graficar",
            bg=self.c_green_primary,
            fg="white",
            activebackground=self.c_green_dark,
            activeforeground="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=18,
            pady=9,
            cursor="hand2",
            command=self.calcular,
        )
        btn_calcular.pack(side="left", padx=(0, 6))

        btn_limpiar = tk.Button(
            entrada_row,
            text="Limpiar Todo",
            bg=self.c_blue_soft,
            fg=self.c_blue_text,
            activebackground="#bae6fd",
            activeforeground=self.c_blue_text,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=14,
            pady=9,
            cursor="hand2",
            command=self.limpiar_todo,
        )
        btn_limpiar.pack(side="left")

        # Cuerpo principal
        cuerpo = tk.Frame(self.root, bg=self.c_bg_app)
        cuerpo.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        panel_izq = tk.Frame(
            cuerpo,
            bg=self.c_card_bg,
            highlightbackground=self.c_border,
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        panel_izq.pack(side="left", fill="y", padx=(0, 12))

        panel_der = tk.Frame(
            cuerpo,
            bg=self.c_card_bg,
            highlightbackground=self.c_border,
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        panel_der.pack(side="right", fill="both", expand=True)

        self._construir_teclado(panel_izq)

        self.notebook_der = ttk.Notebook(panel_der, style="Work.TNotebook")
        self.notebook_der.pack(fill="both", expand=True)

        tab_proc = tk.Frame(self.notebook_der, bg=self.c_card_bg, pady=6)
        tab_graf = tk.Frame(self.notebook_der, bg=self.c_card_bg, pady=6)

        self.notebook_der.add(tab_proc, text="  📋 Procedimiento Paso a Paso  ")
        self.notebook_der.add(tab_graf, text="  📈 Gráfica de la Ecuación  ")

        # Pestaña Procedimiento
        proc_header = tk.Frame(tab_proc, bg=self.c_card_bg)
        proc_header.pack(fill="x", pady=(0, 6))

        tk.Label(
            proc_header,
            text="DESARROLLO SIMBÓLICO Y RESULTADO",
            bg=self.c_card_bg,
            fg=self.c_blue_text,
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left")

        btn_copiar = tk.Button(
            proc_header,
            text="Copiar procedimiento",
            bg=self.c_green_soft,
            fg=self.c_green_text,
            activebackground="#99f6e4",
            font=("Segoe UI", 8, "bold"),
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2",
            command=self.copiar_resultado,
        )
        btn_copiar.pack(side="right")

        self.salida_texto = scrolledtext.ScrolledText(
            tab_proc,
            font=("Consolas", 10),
            bg=self.c_terminal_bg,
            fg="#ecfdf5",
            insertbackground="white",
            relief="flat",
            padx=12,
            pady=10,
            wrap="word",
        )
        self.salida_texto.pack(fill="both", expand=True)
        self.salida_texto.configure(state="disabled")

        # Pestaña Gráfica
        self.contenedor_grafica = tk.Frame(tab_graf, bg="#061a2b")
        self.contenedor_grafica.pack(fill="both", expand=True)

        self.figura = Figure(figsize=(5.8, 4.3), dpi=100, facecolor="#061a2b")
        self.ax = self.figura.add_subplot(111)

        self.canvas_grafica = FigureCanvasTkAgg(self.figura, master=self.contenedor_grafica)
        self.toolbar_grafica = NavigationToolbar2Tk(self.canvas_grafica, self.contenedor_grafica)
        self.toolbar_grafica.configure(background="#0b3954")
        for child in self.toolbar_grafica.winfo_children():
            try:
                child.configure(background="#0b3954", foreground="#e0f2fe")
            except Exception:
                pass
        self.toolbar_grafica.update()

        self.widget_canvas = self.canvas_grafica.get_tk_widget()
        self.widget_canvas.pack(fill="both", expand=True)

        self.panel_sin_grafica = tk.Frame(
            self.contenedor_grafica,
            bg="#0b3954",
            highlightbackground="#2dd4bf",
            highlightthickness=1,
            padx=24,
            pady=24,
        )
        self.lbl_sin_grafica_titulo = tk.Label(
            self.panel_sin_grafica,
            text="Sin gráfica disponible",
            bg="#0b3954",
            fg="#5eead4",
            font=("Segoe UI", 13, "bold"),
        )
        self.lbl_sin_grafica_titulo.pack(pady=(0, 8))

        self.lbl_sin_grafica_detalle = tk.Label(
            self.panel_sin_grafica,
            text="",
            bg="#0b3954",
            fg="#e0f2fe",
            font=("Segoe UI", 10),
            wraplength=460,
            justify="center",
        )
        self.lbl_sin_grafica_detalle.pack()

    def _construir_teclado(self, parent):
        tk.Label(
            parent,
            text="DIFERENCIALES Y VARIABLES",
            bg=self.c_card_bg,
            fg=self.c_green_text,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(0, 4))

        grid_vars = tk.Frame(parent, bg=self.c_card_bg)
        grid_vars.pack(fill="x", pady=(0, 8))

        botones_vars = [
            ("dy", "dy", True),
            ("dx", "dx", True),
            ("dy/dx", "dy/dx", True),
            ("=", " = ", True),
            ("x", "x", False),
            ("y", "y", False),
            ("pi", "pi", False),
            ("E", "E", False),
        ]
        for idx, (texto, ins, es_dif) in enumerate(botones_vars):
            r, c = divmod(idx, 4)
            b = tk.Button(
                grid_vars,
                text=texto,
                font=("Segoe UI", 9, "bold"),
                bg=self.c_green_soft if es_dif else self.c_blue_soft,
                fg=self.c_green_text if es_dif else self.c_blue_text,
                activebackground="#99f6e4" if es_dif else "#bae6fd",
                relief="flat",
                width=7,
                pady=5,
                cursor="hand2",
                command=lambda val=ins: self.insertar_texto(val),
            )
            b.grid(row=r, column=c, padx=3, pady=3)

        tk.Label(
            parent,
            text="FUNCIONES MATEMÁTICAS",
            bg=self.c_card_bg,
            fg=self.c_blue_text,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(2, 4))

        grid_funcs = tk.Frame(parent, bg=self.c_card_bg)
        grid_funcs.pack(fill="x", pady=(0, 8))

        funcs = [
            "sin", "cos", "tan", "cot",
            "sec", "csc", "asin", "acos",
            "atan", "exp", "log", "sqrt",
        ]
        for idx, fn in enumerate(funcs):
            r, c = divmod(idx, 4)
            b = tk.Button(
                grid_funcs,
                text=fn,
                font=("Segoe UI", 9, "bold"),
                bg="#e0f2fe",
                fg="#0369a1",
                activebackground="#bae6fd",
                relief="flat",
                width=7,
                pady=5,
                cursor="hand2",
                command=lambda f=fn: self.insertar_texto(f"{f}("),
            )
            b.grid(row=r, column=c, padx=3, pady=3)

        tk.Label(
            parent,
            text="NÚMEROS Y OPERADORES",
            bg=self.c_card_bg,
            fg=self.c_green_text,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(2, 4))

        grid_num = tk.Frame(parent, bg=self.c_card_bg)
        grid_num.pack(fill="x")

        teclas = [
            ("7", "7"), ("8", "8"), ("9", "9"), ("+", " + "),
            ("4", "4"), ("5", "5"), ("6", "6"), ("-", " - "),
            ("1", "1"), ("2", "2"), ("3", "3"), ("*", "*"),
            ("0", "0"), (".", "."), ("(", "("), (")", ")"),
            ("^", "**"), ("/", "/"), ("←", "BACKSPACE"), ("C", "CLEAR"),
        ]
        for idx, (label, accion) in enumerate(teclas):
            r, c = divmod(idx, 4)
            if accion == "BACKSPACE":
                cmd = self.borrar_uno
                bg_btn = "#fef3c7"
                fg_btn = "#92400e"
            elif accion == "CLEAR":
                cmd = self.borrar_entrada
                bg_btn = "#fee2e2"
                fg_btn = "#991b1b"
            elif label in ("+", "-", "*", "/", "^", "(", ")"):
                cmd = lambda val=accion: self.insertar_texto(val)
                bg_btn = "#d1fae5"
                fg_btn = "#065f46"
            else:
                cmd = lambda val=accion: self.insertar_texto(val)
                bg_btn = "#f1f5f9"
                fg_btn = "#0f172a"

            b = tk.Button(
                grid_num,
                text=label,
                font=("Segoe UI", 9, "bold"),
                bg=bg_btn,
                fg=fg_btn,
                relief="flat",
                width=7,
                pady=5,
                cursor="hand2",
                command=cmd,
            )
            b.grid(row=r, column=c, padx=3, pady=3)

    # -----------------------------------------------------------------
    # ACCIONES DE ENTRADA, MODO Y BOTONES
    # -----------------------------------------------------------------
    def insertar_texto(self, texto):
        self.entrada.configure(state="normal")
        self.entrada.insert(tk.INSERT, texto)
        self.entrada.configure(state="readonly")

    def borrar_uno(self):
        self.entrada.configure(state="normal")
        actual = self.entrada.get()
        if actual:
            self.entrada.delete(len(actual) - 1, tk.END)
        self.entrada.configure(state="readonly")

    def borrar_entrada(self):
        self.entrada.configure(state="normal")
        self.entrada.delete(0, tk.END)
        self.entrada.configure(state="readonly")

    def cambiar_modo(self, nuevo_modo):
        self.modo_var.set(nuevo_modo)
        self._actualizar_visibilidad_modo()

    def _al_cambiar_metodo(self):
        if self.entrada.get().strip() and self.modo_var.get() == "edo":
            self.calcular()

    def _actualizar_visibilidad_modo(self):
        es_edo = self.modo_var.get() == "edo"
        if es_edo:
            self.btn_modo_edo.configure(bg=self.c_green_primary, fg="white")
            self.btn_modo_normal.configure(bg=self.c_blue_soft, fg=self.c_blue_text)
            self.lbl_entrada.configure(text="Ecuación diferencial:")
            self.panel_metodo.pack(side="right")
        else:
            self.btn_modo_normal.configure(bg=self.c_blue_primary, fg="white")
            self.btn_modo_edo.configure(bg=self.c_green_soft, fg=self.c_green_text)
            self.lbl_entrada.configure(text="Expresión matemática:")
            self.panel_metodo.pack_forget()

    def _escribir_salida(self, texto):
        self.salida_texto.configure(state="normal")
        self.salida_texto.delete("1.0", tk.END)
        self.salida_texto.insert(tk.END, texto)
        self.salida_texto.configure(state="disabled")

    def copiar_resultado(self):
        contenido = self.salida_texto.get("1.0", tk.END).strip()
        if not contenido:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(contenido)
        messagebox.showinfo("Copiado", "El procedimiento se copió al portapapeles.")

    def limpiar_todo(self):
        self.borrar_entrada()
        self._escribir_salida("")
        self._mostrar_mensaje_grafica(
            "Sin gráfica generada aún",
            "Ingresa una función o ecuación diferencial con los botones y pulsa 'Resolver y Graficar'.",
        )

    def calcular(self):
        expr_texto = self.entrada.get().strip()
        try:
            if self.modo_var.get() == "normal":
                texto_proc, expr_simp = evaluar_calculadora_normal(expr_texto)
                self._escribir_salida(texto_proc)
                self.graficar_funcion_normal(expr_simp)
                self.notebook_der.select(0)
            else:
                texto_proc, ld_expr, sol_eq = resolver_edo_con_procedimiento(
                    expr_texto, self.metodo_var.get()
                )
                self._escribir_salida(texto_proc)
                if ld_expr is not None:
                    self.graficar_edo(ld_expr, sol_eq)
                else:
                    self._mostrar_mensaje_grafica(
                        "No se pudo graficar la EDO",
                        "Verifica que la ecuación diferencial esté bien escrita.",
                    )
                self.notebook_der.select(0)
        except Exception as exc:
            messagebox.showerror("Error en la operación", str(exc))

    # -----------------------------------------------------------------
    # GRÁFICA ESTILO "BLUEPRINT TÉCNICO"
    # -----------------------------------------------------------------
    def _mostrar_mensaje_grafica(self, titulo, detalle):
        self.widget_canvas.pack_forget()
        self.toolbar_grafica.pack_forget()
        self.lbl_sin_grafica_titulo.configure(text=f"⚠  {titulo}")
        self.lbl_sin_grafica_detalle.configure(text=detalle)
        self.panel_sin_grafica.place(relx=0.5, rely=0.5, anchor="center")

    def _mostrar_lienzo_grafica(self):
        self.panel_sin_grafica.place_forget()
        self.toolbar_grafica.pack(side="bottom", fill="x")
        self.widget_canvas.pack(fill="both", expand=True)

    def _preparar_lienzo_blueprint(self, titulo, subtitulo=""):
        self.figura.clear()
        self.ax = self.figura.add_subplot(111)
        self.ax.set_facecolor("#082438")

        self.ax.spines["top"].set_visible(False)
        self.ax.spines["right"].set_visible(False)
        self.ax.spines["left"].set_color("#38bdf8")
        self.ax.spines["bottom"].set_color("#38bdf8")
        self.ax.spines["left"].set_linewidth(1.2)
        self.ax.spines["bottom"].set_linewidth(1.2)

        self.ax.tick_params(colors="#bae6fd", labelsize=9)
        self.ax.grid(True, which="major", linestyle=":", linewidth=0.7, color="#1e5f74", alpha=0.85)
        self.ax.axhline(0, color="#7dd3fc", linewidth=1.1, alpha=0.65, zorder=2)
        self.ax.axvline(0, color="#7dd3fc", linewidth=1.1, alpha=0.65, zorder=2)

        if subtitulo:
            self.ax.set_title(
                f"{titulo}\n{subtitulo}",
                fontsize=10,
                fontweight="bold",
                color="#5eead4",
                pad=10,
            )
        else:
            self.ax.set_title(titulo, fontsize=11, fontweight="bold", color="#5eead4", pad=10)

        self.ax.set_xlabel("Eje X", fontsize=9, fontweight="bold", color="#38bdf8", labelpad=6)
        self.ax.set_ylabel("Eje Y", fontsize=9, fontweight="bold", color="#38bdf8", labelpad=6)

    def graficar_funcion_normal(self, expr):
        simbolos = expr.free_symbols

        if not simbolos:
            self._mostrar_mensaje_grafica(
                "Esta expresión no tiene gráfica de función",
                f"El resultado es un valor constante ({expr}), no una función en términos de x.",
            )
            return

        if len(simbolos) > 1 or x not in simbolos:
            vars_str = ", ".join(str(s) for s in simbolos)
            self._mostrar_mensaje_grafica(
                "No se puede graficar en el plano 2D",
                f"La expresión contiene ({vars_str}). Usa solo la variable 'x' para graficar una función.",
            )
            return

        try:
            f_num = sp.lambdify(x, expr, modules=["numpy"])
            xs = np.linspace(-10, 10, 1000)

            with np.errstate(all="ignore"):
                ys = f_num(xs)

            if np.isscalar(ys):
                self._mostrar_mensaje_grafica(
                    "Esta expresión no tiene gráfica variable",
                    "La expresión simplificada es constante y no depende de x.",
                )
                return

            ys = np.array(ys, dtype=complex)
            mascara_real = np.isreal(ys) & np.isfinite(ys.real)
            ys_real = np.where(mascara_real, ys.real, np.nan)

            if np.all(np.isnan(ys_real)):
                self._mostrar_mensaje_grafica(
                    "Sin gráfica real en [-10, 10]",
                    "La función no devuelve números reales en este rango (por ejemplo sqrt(-x**2 - 1)).",
                )
                return

            saltos = np.abs(np.diff(ys_real)) > 20
            ys_real[:-1][saltos] = np.nan

            self._mostrar_lienzo_grafica()
            self._preparar_lienzo_blueprint(
                f"Curva de y = {expr}",
                "Trazado técnico en [-10, 10]",
            )

            self.ax.plot(xs, ys_real, color="#0d9488", linewidth=5.0, alpha=0.22, zorder=3)
            self.ax.plot(xs, ys_real, color="#34d399", linewidth=2.0, zorder=4)
            self.ax.set_ylim(-10, 10)
            self.canvas_grafica.draw()
        except Exception as exc:
            self._mostrar_mensaje_grafica("Error al graficar", str(exc))

    def graficar_edo(self, ld_expr, sol_eq=None):
        """Dibuja el campo de direcciones y la familia de curvas solución."""
        try:
            f_pend = sp.lambdify((x, y), ld_expr, modules=["numpy"])
            grid_x = np.linspace(-6, 6, 21)
            grid_y = np.linspace(-6, 6, 21)
            GX, GY = np.meshgrid(grid_x, grid_y)

            with np.errstate(all="ignore"):
                slope = f_pend(GX, GY)
            slope = np.array(slope, dtype=float)
            slope[~np.isfinite(slope)] = np.nan

            ux = np.ones_like(slope)
            uy = slope
            norm = np.hypot(ux, uy)
            norm = np.where(norm == 0, 1.0, norm)
            ux_n = ux / norm
            uy_n = uy / norm

            self._mostrar_lienzo_grafica()
            self._preparar_lienzo_blueprint(
                f"EDO: dy/dx = {ld_expr}",
                "Campo de direcciones y familia de curvas solución",
            )

            self.ax.quiver(
                GX,
                GY,
                ux_n,
                uy_n,
                color="#38bdf8",
                alpha=0.55,
                angles="xy",
                scale_units="xy",
                scale=2.2,
                width=0.003,
                headwidth=0,
                headlength=0,
                zorder=2,
            )

            explicitas = intentar_explicitar_y(sol_eq)
            xs = np.linspace(-6, 6, 600)
            c_vals = [-3, -1.5, 0, 1.5, 3]

            for expr_y in explicitas[:2]:
                if C in expr_y.free_symbols:
                    for cv in c_vals:
                        try:
                            f_sol = sp.lambdify(x, expr_y.subs(C, cv), modules=["numpy"])
                            with np.errstate(all="ignore"):
                                ys = np.array(f_sol(xs), dtype=complex)
                            ys_r = np.where(np.isreal(ys) & np.isfinite(ys.real), ys.real, np.nan)
                            ys_r[np.abs(ys_r) > 15] = np.nan
                            saltos = np.abs(np.diff(ys_r)) > 10
                            ys_r[:-1][saltos] = np.nan
                            self.ax.plot(xs, ys_r, linewidth=1.8, alpha=0.88, zorder=4)
                        except Exception:
                            continue
                else:
                    try:
                        f_sol = sp.lambdify(x, expr_y, modules=["numpy"])
                        with np.errstate(all="ignore"):
                            ys = np.array(f_sol(xs), dtype=complex)
                        ys_r = np.where(np.isreal(ys) & np.isfinite(ys.real), ys.real, np.nan)
                        ys_r[np.abs(ys_r) > 15] = np.nan
                        self.ax.plot(xs, ys_r, color="#34d399", linewidth=2.4, zorder=5)
                    except Exception:
                        pass

            self.ax.set_xlim(-6, 6)
            self.ax.set_ylim(-6, 6)
            self.canvas_grafica.draw()
        except Exception:
            self._mostrar_mensaje_grafica(
                "Campo de pendientes no disponible",
                "La EDO se resolvió en el procedimiento, pero no se pudo evaluar numéricamente en la rejilla.",
            )

    # -----------------------------------------------------------------
    # VENTANAS SECUNDARIAS: EJEMPLOS RESUELTOS Y GUÍA
    # -----------------------------------------------------------------
    def abrir_ejemplos_resueltos(self):
        win = tk.Toplevel(self.root)
        win.title("Ejemplos Resueltos")
        win.geometry("500x310")
        win.configure(bg=self.c_card_bg)

        tk.Label(
            win,
            text="Selecciona un ejemplo para cargarlo y resolverlo:",
            bg=self.c_card_bg,
            fg=self.c_blue_text,
            font=("Segoe UI", 11, "bold"),
        ).pack(pady=(14, 8))

        for nombre, ec in EJEMPLOS_RESUELTOS.items():
            row = tk.Frame(win, bg=self.c_card_bg, padx=16, pady=4)
            row.pack(fill="x")
            tk.Label(row, text=f"{nombre}: {ec}", bg=self.c_card_bg, font=("Consolas", 10)).pack(side="left")

            def cargar_y_cerrar(ecuacion=ec, ventana=win):
                self.cambiar_modo("edo")
                self.borrar_entrada()
                self.insertar_texto(ecuacion)
                ventana.destroy()
                self.calcular()

            tk.Button(
                row,
                text="Cargar",
                bg=self.c_green_primary,
                fg="white",
                relief="flat",
                padx=10,
                pady=2,
                cursor="hand2",
                command=cargar_y_cerrar,
            ).pack(side="right")

    def abrir_guia(self):
        win = tk.Toplevel(self.root)
        win.title("Guía de Usuario — CalcEDO Pro")
        win.geometry("540x360")
        win.configure(bg=self.c_card_bg)

        txt = scrolledtext.ScrolledText(win, wrap="word", font=("Segoe UI", 10), padx=14, pady=12)
        txt.pack(fill="both", expand=True)
        txt.insert(
            tk.END,
            "GUÍA RÁPIDA — CALCEDO PRO\n\n"
            "1. Usa los botones en pantalla para escribir expresiones o ecuaciones diferenciales.\n"
            "2. Formatos aceptados en modo EDO: dy/dx = ..., o forma diferencial M*dx + N*dy = 0.\n"
            "3. El sistema resuelve por Variables Separables, Homogéneas (u = y/x y u = x/y) "
            "y el motor general de SymPy (dsolve), mostrando además el despeje explícito para y cuando es posible.\n",
        )
        txt.configure(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    app = CalculadoraApp(root)
    root.mainloop()