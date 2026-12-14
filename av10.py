import contextlib
import io
import re
import sys
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

import matplotlib
matplotlib.use("TkAgg")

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
# 0. ADAPTACIÓN PARA macOS / WINDOWS
# =====================================================================
ES_MAC = (sys.platform == "darwin")
FUENTE_UI = "Helvetica Neue" if ES_MAC else "Segoe UI"
FUENTE_MONO = "Menlo" if ES_MAC else "Consolas"


class BotonColor(tk.Label):
    """Botón compatible con colores personalizados en macOS Aqua."""

    def __init__(
        self,
        master,
        command=None,
        activebackground=None,
        activeforeground=None,
        **kwargs,
    ):
        self._command = command
        self._bg_normal = kwargs.get("bg", "#e2e8f0")
        self._fg_normal = kwargs.get("fg", "#0f172a")
        self._bg_hover = activebackground or self._bg_normal
        self._fg_hover = activeforeground or self._fg_normal
        kwargs.setdefault("cursor", "hand2")
        kwargs.setdefault("relief", "flat")
        super().__init__(master, **kwargs)
        self.bind("<Button-1>", self._al_clic)
        self.bind("<Enter>", self._al_entrar)
        self.bind("<Leave>", self._al_salir)

    def _al_clic(self, _event=None):
        if self._command:
            self._command()

    def _al_entrar(self, _event=None):
        super().configure(bg=self._bg_hover, fg=self._fg_hover)

    def _al_salir(self, _event=None):
        super().configure(bg=self._bg_normal, fg=self._fg_normal)

    def configure(self, cnf=None, **kw):
        if "bg" in kw:
            self._bg_normal = kw["bg"]
            if "activebackground" not in kw:
                self._bg_hover = kw["bg"]
        if "fg" in kw:
            self._fg_normal = kw["fg"]
            if "activeforeground" not in kw:
                self._fg_hover = kw["fg"]
        if "activebackground" in kw:
            self._bg_hover = kw.pop("activebackground")
        if "activeforeground" in kw:
            self._fg_hover = kw.pop("activeforeground")
        return super().configure(cnf, **kw)

    config = configure


WidgetBoton = BotonColor if ES_MAC else tk.Button


# =====================================================================
# 1. LÓGICA MATEMÁTICA (SYMPY)
# =====================================================================
x, y, u, C, D = sp.symbols("x y u C D")

transformaciones = standard_transformations + (implicit_multiplication_application,)

funciones = {
    "x": x,
    "y": y,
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
    "exp": sp.exp,
    "log": sp.log,
    "sqrt": sp.sqrt,
    "pi": sp.pi,
    "E": sp.E,
}

# Catálogo oficial de ejemplos resueltos
EJEMPLOS_RESUELTOS = {
    "Programa 1": "dy/dx = 4-2*x",
    "Programa 2": "dy/dx = 3*x**2/y",
    "Programa 3": "dy/dx = x*(y**2 + 1)",
    "Programa 4": "dy/dx = x/y",
    "Programa 5": "dy/dx = 2*x/y",
}


def normalizar_ecuacion(ecua):
    """Convierte entradas con 'dy/dx' o forma diferencial 'M*dx + N*dy = 0' a una forma con 'D'."""
    texto = ecua.replace(" ", "")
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
        if remanente != 0 or coef_dy == 0:
            raise ValueError("No se pudo convertir la forma diferencial a dy/dx.")

        pendiente = sp.simplify(-coef_dx / coef_dy)
        return f"D = ({sp.sstr(pendiente)})"

    return f"{izq} = {der}"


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
        print(f"\n[Resultado Final]\n   {var_y} = {cte}")
        return True, sp.Eq(var_y, cte)

    integral_y = sp.integrate(1 / partey, var_y)
    integral_x = sp.integrate(partex, var_x)

    print("\n[Paso 2] Integración en ambos lados:")
    print(f"   • ∫ (1 / ({partey})) d{var_y}  =  {integral_y}")
    print(f"   • ∫ ({partex}) d{var_x}        =  {integral_x}")

    print("\n[Resultado Final] (Variables separadas por la igualdad):")
    print(f"   {integral_y} = {integral_x} + {cte}")
    return True, sp.Eq(integral_y, integral_x + cte)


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


def ejecutar_resolucion(ld_expr, opcion_metodo):
    """Ejecuta variables separables, homogéneas, o ambos métodos según la elección."""
    resuelto_alguna = False
    solucion_eq = None

    if opcion_metodo in ("1", "todos", "ambos", ""):
        res_sep, eq_sep = resolver_separable(ld_expr, x, y, C)
        res_hom, eq_hom = resolver_homogenea_ambas(ld_expr)
        resuelto_alguna = res_sep or res_hom
        solucion_eq = eq_sep if res_sep else eq_hom
    elif opcion_metodo == "2":
        resuelto_alguna, solucion_eq = resolver_separable(ld_expr, x, y, C)
    elif opcion_metodo == "3":
        resuelto_alguna, solucion_eq = resolver_homogenea_ambas(ld_expr)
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
    """Evalúa expresiones algebraicas y numéricas y devuelve (texto, expr_simplificada)."""
    texto = expr_texto.strip()
    if not texto:
        raise ValueError("Ingresa una expresión utilizando los botones.")

    if "=" in texto:
        raise ValueError(
            "En el modo Calculadora Normal no uses '='. Cambia a modo EDO si deseas resolver ecuaciones."
        )

    expr = parse_expr(texto, local_dict=funciones, transformations=transformaciones)
    simplificada = sp.simplify(expr)

    salida = [
        "═" * 60,
        "  CALCULADORA NORMAL — EVALUACIÓN",
        "═" * 60,
        f"• Expresión ingresada    : {texto}",
        f"• Forma simbólica exacta : {simplificada}",
    ]
    if not simplificada.free_symbols:
        aprox = sp.N(simplificada, 12)
        salida.append(f"• Valor decimal (12 díg) : {aprox}")
    else:
        expandida = sp.expand(expr)
        if expandida != simplificada:
            salida.append(f"• Forma expandida        : {expandida}")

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
            font=(FUENTE_UI, 11 if ES_MAC else 10, "bold"),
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
            font=(FUENTE_UI, 18 if ES_MAC else 17, "bold"),
        ).pack(side="left")

        tk.Label(
            title_box,
            text="  |  Calculadora Simbólica, EDOs y Graficador",
            bg=self.c_header_bg,
            fg="#e0f2fe",
            font=(FUENTE_UI, 13 if ES_MAC else 12),
        ).pack(side="left", pady=(2, 0))

        # Botones superiores derechos: Guía de Usuario y Ejemplos Resueltos
        btn_guia = WidgetBoton(
            header,
            text="📘  Guía de Usuario",
            bg=self.c_green_primary,
            fg="white",
            activebackground=self.c_green_dark,
            activeforeground="white",
            font=(FUENTE_UI, 11 if ES_MAC else 10, "bold"),
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2",
            command=self.abrir_guia,
        )
        btn_guia.pack(side="right", padx=(8, 0))

        btn_ejemplos = WidgetBoton(
            header,
            text="📚  Ejemplos Resueltos",
            bg=self.c_blue_primary,
            fg="white",
            activebackground=self.c_blue_dark,
            activeforeground="white",
            font=(FUENTE_UI, 11 if ES_MAC else 10, "bold"),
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
            font=(FUENTE_UI, 11 if ES_MAC else 10, "bold"),
        ).pack(side="left", padx=(0, 8))

        self.btn_modo_normal = WidgetBoton(
            mode_card,
            text="Calculadora Normal",
            font=(FUENTE_UI, 11 if ES_MAC else 10, "bold"),
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
            command=lambda: self.cambiar_modo("normal"),
        )
        self.btn_modo_normal.pack(side="left", padx=(0, 8))

        self.btn_modo_edo = WidgetBoton(
            mode_card,
            text="Calculadora EDO / Integrales",
            font=(FUENTE_UI, 11 if ES_MAC else 10, "bold"),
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
            font=(FUENTE_UI, 11 if ES_MAC else 10, "bold"),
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
                highlightthickness=0,
                font=(FUENTE_UI, 10 if ES_MAC else 9, "bold"),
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
            font=(FUENTE_UI, 11 if ES_MAC else 10, "bold"),
        )
        self.lbl_entrada.pack(side="left")

        self.badge_estado = tk.Label(
            top_input_info,
            text="🔒 Entrada exclusiva mediante botones",
            bg=self.c_blue_soft,
            fg=self.c_blue_text,
            font=(FUENTE_UI, 9 if ES_MAC else 8, "bold"),
            padx=8,
            pady=2,
        )
        self.badge_estado.pack(side="right")

        entrada_row = tk.Frame(input_card, bg=self.c_card_bg)
        entrada_row.pack(fill="x")

        self.entrada = tk.Entry(
            entrada_row,
            font=(FUENTE_MONO, 16 if ES_MAC else 15, "bold"),
            relief="solid",
            bd=1,
            readonlybackground="#f0fdf4",
            fg="#064e3b",
            state="readonly",
        )
        self.entrada.pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 10))
        for ev in ("<Key>", "<<Paste>>", "<<Cut>>", "<Command-v>", "<Command-V>", "<Command-x>", "<Command-X>"):
            self.entrada.bind(ev, lambda _e: "break")

        btn_calcular = WidgetBoton(
            entrada_row,
            text="▶  Resolver y Graficar",
            bg=self.c_green_primary,
            fg="white",
            activebackground=self.c_green_dark,
            activeforeground="white",
            font=(FUENTE_UI, 11 if ES_MAC else 10, "bold"),
            relief="flat",
            padx=18,
            pady=9,
            cursor="hand2",
            command=self.calcular,
        )
        btn_calcular.pack(side="left", padx=(0, 6))

        btn_limpiar = WidgetBoton(
            entrada_row,
            text="Limpiar Todo",
            bg=self.c_blue_soft,
            fg=self.c_blue_text,
            activebackground="#bae6fd",
            activeforeground=self.c_blue_text,
            font=(FUENTE_UI, 11 if ES_MAC else 10, "bold"),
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
            font=(FUENTE_UI, 10 if ES_MAC else 9, "bold"),
        ).pack(side="left")

        btn_copiar = WidgetBoton(
            proc_header,
            text="Copiar procedimiento",
            bg=self.c_green_soft,
            fg=self.c_green_text,
            activebackground="#99f6e4",
            font=(FUENTE_UI, 9 if ES_MAC else 8, "bold"),
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2",
            command=self.copiar_resultado,
        )
        btn_copiar.pack(side="right")

        self.salida_texto = scrolledtext.ScrolledText(
            tab_proc,
            font=(FUENTE_MONO, 11 if ES_MAC else 10),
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
            font=(FUENTE_UI, 14 if ES_MAC else 13, "bold"),
        )
        self.lbl_sin_grafica_titulo.pack(pady=(0, 8))

        self.lbl_sin_grafica_detalle = tk.Label(
            self.panel_sin_grafica,
            text="",
            bg="#0b3954",
            fg="#e0f2fe",
            font=(FUENTE_UI, 11 if ES_MAC else 10),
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
            font=(FUENTE_UI, 10 if ES_MAC else 9, "bold"),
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
            b = WidgetBoton(
                grid_vars,
                text=texto,
                font=(FUENTE_UI, 10 if ES_MAC else 9, "bold"),
                bg=self.c_green_soft if es_dif else self.c_blue_soft,
                fg=self.c_green_text if es_dif else self.c_blue_text,
                activebackground="#99f6e4" if es_dif else "#bae6fd",
                relief="flat",
                width=7,
                pady=6 if ES_MAC else 5,
                cursor="hand2",
                command=lambda val=ins: self.insertar_texto(val),
            )
            b.grid(row=r, column=c, padx=3, pady=3)

        tk.Label(
            parent,
            text="FUNCIONES MATEMÁTICAS",
            bg=self.c_card_bg,
            fg=self.c_blue_text,
            font=(FUENTE_UI, 10 if ES_MAC else 9, "bold"),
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
            b = WidgetBoton(
                grid_funcs,
                text=fn,
                font=(FUENTE_UI, 10 if ES_MAC else 9, "bold"),
                bg="#e0f2fe",
                fg="#0369a1",
                activebackground="#bae6fd",
                relief="flat",
                width=7,
                pady=6 if ES_MAC else 5,
                cursor="hand2",
                command=lambda f=fn: self.insertar_texto(f"{f}("),
            )
            b.grid(row=r, column=c, padx=3, pady=3)

        tk.Label(
            parent,
            text="NÚMEROS Y OPERADORES",
            bg=self.c_card_bg,
            fg=self.c_green_text,
            font=(FUENTE_UI, 10 if ES_MAC else 9, "bold"),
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
                hover_btn = "#fde68a"
            elif accion == "CLEAR":
                cmd = self.borrar_entrada
                bg_btn = "#fee2e2"
                fg_btn = "#991b1b"
                hover_btn = "#fecaca"
            elif label in ("+", "-", "*", "/", "^", "(", ")"):
                cmd = lambda val=accion: self.insertar_texto(val)
                bg_btn = "#d1fae5"
                fg_btn = "#065f46"
                hover_btn = "#a7f3d0"
            else:
                cmd = lambda val=accion: self.insertar_texto(val)
                bg_btn = "#f1f5f9"
                fg_btn = "#0f172a"
                hover_btn = "#e2e8f0"

            b = WidgetBoton(
                grid_num,
                text=label,
                font=(FUENTE_UI, 10 if ES_MAC else 9, "bold"),
                bg=bg_btn,
                fg=fg_btn,
                activebackground=hover_btn,
                relief="flat",
                width=7,
                pady=6 if ES_MAC else 5,
                cursor="hand2",
                command=cmd,
            )
            b.grid(row=r, column=c, padx=3, pady=3)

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
                "Trazado técnico con puntos de intersección",
            )

            self.ax.plot(xs, ys_real, color="#0d9488", linewidth=5.0, alpha=0.22, zorder=3)
            self.ax.plot(xs, ys_real, color="#2dd4bf", linewidth=2.3, label=f"y = {expr}", zorder=4)

            try:
                y0_val = complex(f_num(0.0))
                if np.isreal(y0_val) and np.isfinite(y0_val.real) and abs(y0_val.real) < 50:
                    self.ax.scatter(
                        [0.0],
                        [y0_val.real],
                        color="#38bdf8",
                        edgecolor="#ffffff",
                        s=55,
                        zorder=5,
                        label=f"Corte Y: (0, {round(float(y0_val.real), 2)})",
                    )
            except Exception:
                pass

            raices_x = []
            for i in range(len(xs) - 1):
                y1, y2 = ys_real[i], ys_real[i + 1]
                if np.isfinite(y1) and np.isfinite(y2) and abs(y2 - y1) < 5:
                    if y1 == 0:
                        raices_x.append(xs[i])
                    elif y1 * y2 < 0:
                        xr = xs[i] - y1 * (xs[i + 1] - xs[i]) / (y2 - y1)
                        raices_x.append(xr)

            if raices_x:
                raices_arr = np.array(raices_x[:6])
                self.ax.scatter(
                    raices_arr,
                    np.zeros_like(raices_arr),
                    marker="D",
                    color="#4ade80",
                    edgecolor="#061a2b",
                    s=45,
                    zorder=6,
                    label="Raíces f(x) = 0",
                )

            y_validos = ys_real[np.isfinite(ys_real)]
            y_min, y_max = np.percentile(y_validos, 2), np.percentile(y_validos, 98)
            margen = max(1.0, (y_max - y_min) * 0.22)
            self.ax.set_ylim(max(-40, y_min - margen), min(40, y_max + margen))

            self.ax.legend(
                loc="upper right",
                facecolor="#0b3954",
                edgecolor="#2dd4bf",
                labelcolor="#e0f2fe",
                fontsize=8,
            )
            self.figura.tight_layout()
            self.canvas_grafica.draw()

        except Exception as err:
            self._mostrar_mensaje_grafica(
                "No se pudo generar la gráfica",
                f"Esta expresión no tiene gráfica válida ({err}).",
            )

    def graficar_edo(self, ld_expr, solucion_eq):
        if ld_expr is None:
            self._mostrar_mensaje_grafica(
                "No hay gráfica disponible para esta ecuación",
                "No se pudo despejar dy/dx, por lo que no puede representarse su campo de direcciones.",
            )
            return

        simbolos_extra = ld_expr.free_symbols - {x, y}
        if simbolos_extra:
            self._mostrar_mensaje_grafica(
                "No se puede graficar la ecuación",
                f"La derivada contiene símbolos no numéricos adicionales: {simbolos_extra}.",
            )
            return

        try:
            f_pend = sp.lambdify((x, y), ld_expr, modules=["numpy"])

            gx = np.linspace(-5, 5, 22)
            gy = np.linspace(-5, 5, 22)
            X, Y = np.meshgrid(gx, gy)

            with np.errstate(all="ignore"):
                U_raw = np.ones_like(X, dtype=float)
                V_raw = f_pend(X, Y)
                if np.isscalar(V_raw):
                    V_raw = np.full_like(X, float(V_raw))
                else:
                    V_raw = np.array(V_raw, dtype=complex)
                    valido = np.isreal(V_raw) & np.isfinite(V_raw.real)
                    V_raw = np.where(valido, V_raw.real, np.nan)

            if np.all(np.isnan(V_raw)):
                self._mostrar_mensaje_grafica(
                    "Esta ecuación diferencial no tiene gráfica real",
                    "La pendiente dy/dx no toma valores reales en el plano XY.",
                )
                return

            magnitud = np.clip(np.abs(V_raw), 0, 10)
            norma = np.hypot(U_raw, V_raw)
            norma = np.where(norma == 0, 1.0, norma)
            U_norm = U_raw / norma
            V_norm = V_raw / norma

            self._mostrar_lienzo_grafica()
            sub = (
                f"Solución: {solucion_eq.lhs} = {solucion_eq.rhs}"
                if solucion_eq is not None
                else "Campo vectorial y trayectorias"
            )
            self._preparar_lienzo_blueprint(f"EDO: dy/dx = {ld_expr}", sub)

            quiver = self.ax.quiver(
                X,
                Y,
                U_norm,
                V_norm,
                magnitud,
                cmap="YlGnBu",
                pivot="mid",
                scale=28,
                width=0.0032,
                zorder=2,
            )
            cbar = self.figura.colorbar(quiver, ax=self.ax, pad=0.02, fraction=0.04)
            cbar.set_label("|dy/dx|", color="#5eead4", fontsize=8)
            cbar.ax.tick_params(colors="#bae6fd", labelsize=8)

            puntos_inicio = [(-2.5, -2.0), (-2.0, 2.5), (0.0, -1.0), (0.0, 1.2), (2.2, -1.8), (2.5, 2.0)]
            paleta_tray = ["#2dd4bf", "#4ade80", "#38bdf8", "#a7f3d0", "#67e8f9", "#86efac"]

            for idx_p, (x0, y0) in enumerate(puntos_inicio):
                xs_pos, ys_pos = self._integrar_rk4(f_pend, x0, y0, 5.0, 0.04)
                xs_neg, ys_neg = self._integrar_rk4(f_pend, x0, y0, -5.0, -0.04)
                xs_tot = np.concatenate([xs_neg[::-1], xs_pos[1:]])
                ys_tot = np.concatenate([ys_neg[::-1], ys_pos[1:]])

                if np.sum(np.isfinite(ys_tot)) > 5:
                    color_c = paleta_tray[idx_p % len(paleta_tray)]
                    self.ax.plot(xs_tot, ys_tot, color=color_c, linewidth=2.2, zorder=4)
                    self.ax.plot(
                        x0,
                        y0,
                        marker="o",
                        markersize=5,
                        color="#ffffff",
                        markeredgecolor=color_c,
                        markeredgewidth=1.8,
                        zorder=5,
                    )

            self.ax.set_xlim(-5, 5)
            self.ax.set_ylim(-5, 5)
            self.figura.tight_layout()
            self.canvas_grafica.draw()

        except Exception as err:
            self._mostrar_mensaje_grafica(
                "No se pudo graficar esta ecuación diferencial",
                f"La ecuación no admite representación gráfica en el plano ({err}).",
            )

    @staticmethod
    def _integrar_rk4(f, x0, y0, x_fin, h):
        xs = [x0]
        ys = [y0]
        curr_x, curr_y = float(x0), float(y0)
        pasos = int(abs((x_fin - x0) / h))

        for _ in range(pasos):
            try:
                with np.errstate(all="ignore"):
                    k1 = float(np.real(f(curr_x, curr_y)))
                    k2 = float(np.real(f(curr_x + 0.5 * h, curr_y + 0.5 * h * k1)))
                    k3 = float(np.real(f(curr_x + 0.5 * h, curr_y + 0.5 * h * k2)))
                    k4 = float(np.real(f(curr_x + h, curr_y + h * k3)))
                next_y = curr_y + (h / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
                next_x = curr_x + h

                if not np.isfinite(next_y) or abs(next_y) > 7.5:
                    break
                xs.append(next_x)
                ys.append(next_y)
                curr_x, curr_y = next_x, next_y
            except Exception:
                break

        return np.array(xs), np.array(ys)

    # -----------------------------------------------------------------
    # MANIPULACIÓN DEL ENTRY (SOLO BOTONES)
    # -----------------------------------------------------------------
    def _set_entrada_texto(self, nuevo_texto):
        self.entrada.configure(state="normal")
        self.entrada.delete(0, tk.END)
        self.entrada.insert(0, nuevo_texto)
        self.entrada.icursor(tk.END)
        self.entrada.configure(state="readonly")

    def insertar_texto(self, texto):
        self.entrada.configure(state="normal")
        self.entrada.insert(tk.END, texto)
        self.entrada.icursor(tk.END)
        self.entrada.configure(state="readonly")

    def borrar_uno(self):
        actual = self.entrada.get()
        if not actual:
            return
        if actual.endswith("dy/dx = "):
            nuevo = actual[:-8]
        else:
            nuevo = actual[:-1]
        self._set_entrada_texto(nuevo)

    def borrar_entrada(self):
        if self.modo_var.get() == "edo" and self.metodo_var.get() == "2":
            self._set_entrada_texto("dy/dx = ")
        else:
            self._set_entrada_texto("")

    def limpiar_todo(self):
        self.borrar_entrada()
        self._escribir_salida("")
        self._mostrar_mensaje_grafica(
            "Gráfica limpiada",
            "Ingresa una nueva ecuación o función con los botones y pulsa 'Resolver y Graficar'.",
        )

    def copiar_resultado(self):
        contenido = self.salida_texto.get("1.0", tk.END).strip()
        if contenido:
            self.root.clipboard_clear()
            self.root.clipboard_append(contenido)
            messagebox.showinfo("Copiado", "El procedimiento se copió al portapapeles.")

    # -----------------------------------------------------------------
    # CAMBIO DE MODOS Y MÉTODOS
    # -----------------------------------------------------------------
    def cambiar_modo(self, nuevo_modo):
        self.modo_var.set(nuevo_modo)
        self._actualizar_visibilidad_modo()

    def _al_cambiar_metodo(self):
        if self.modo_var.get() != "edo":
            return

        metodo = self.metodo_var.get()
        actual = self.entrada.get().strip()

        if metodo == "2":
            if not actual or "dy/dx" not in actual:
                self._set_entrada_texto("dy/dx = ")
        else:
            if actual == "dy/dx =":
                self._set_entrada_texto("")

    def _actualizar_visibilidad_modo(self):
        modo = self.modo_var.get()
        if modo == "edo":
            self.btn_modo_edo.configure(bg=self.c_blue_primary, fg="white", activebackground=self.c_blue_dark)
            self.btn_modo_normal.configure(bg="#e2e8f0", fg="#334155", activebackground="#cbd5e1")
            self.panel_metodo.pack(side="right")
            self.lbl_entrada.configure(text="Ecuación diferencial (Modo EDO):")
            self._al_cambiar_metodo()
        else:
            self.btn_modo_normal.configure(bg=self.c_blue_primary, fg="white", activebackground=self.c_blue_dark)
            self.btn_modo_edo.configure(bg="#e2e8f0", fg="#334155", activebackground="#cbd5e1")
            self.panel_metodo.pack_forget()
            self.lbl_entrada.configure(text="Expresión o función f(x) (Calculadora Normal):")
            if self.entrada.get().strip() == "dy/dx =":
                self._set_entrada_texto("")

    def _escribir_salida(self, contenido):
        self.salida_texto.configure(state="normal")
        self.salida_texto.delete("1.0", tk.END)
        self.salida_texto.insert("1.0", contenido)
        self.salida_texto.configure(state="disabled")

    def calcular(self):
        texto = self.entrada.get().strip()
        if not texto or texto == "dy/dx =":
            messagebox.showwarning("Entrada incompleta", "Construye la ecuación o expresión utilizando los botones.")
            return

        try:
            if self.modo_var.get() == "edo":
                procedimiento, ld_expr, solucion_eq = resolver_edo_con_procedimiento(
                    texto, self.metodo_var.get()
                )
                self._escribir_salida(procedimiento)
                self.graficar_edo(ld_expr, solucion_eq)
            else:
                resultado, expr_simp = evaluar_calculadora_normal(texto)
                self._escribir_salida(resultado)
                self.graficar_funcion_normal(expr_simp)
        except Exception as err:
            self._escribir_salida(f"✖ Error al procesar la entrada:\n{err}")
            self._mostrar_mensaje_grafica(
                "No se puede mostrar gráfica",
                f"La expresión contiene un error de sintaxis o matemático:\n{err}",
            )

    # -----------------------------------------------------------------
    # VENTANA DE EJEMPLOS RESUELTOS (PROGRAMA 1 AL PROGRAMA 5)
    # -----------------------------------------------------------------
    def abrir_ejemplos_resueltos(self):
        win = tk.Toplevel(self.root)
        win.title("Ejemplos Resueltos • CalcEDO Pro")
        win.geometry("880x600")
        win.configure(bg=self.c_bg_app)
        win.transient(self.root)

        top = tk.Frame(win, bg=self.c_header_bg, padx=16, pady=12)
        top.pack(fill="x")
        tk.Label(
            top,
            text="📚  Ejemplos Resueltos (Programas 1 al 5)",
            bg=self.c_header_bg,
            fg="#34d399",
            font=(FUENTE_UI, 15 if ES_MAC else 14, "bold"),
        ).pack(anchor="w")
        tk.Label(
            top,
            text="Selecciona un programa para inspeccionar su desarrollo paso a paso o cargarlo en la calculadora.",
            bg=self.c_header_bg,
            fg="#e0f2fe",
            font=(FUENTE_UI, 10 if ES_MAC else 9),
        ).pack(anchor="w")

        tk.Frame(win, bg="#10b981", height=3).pack(fill="x")

        contenedor = tk.Frame(win, bg=self.c_bg_app, padx=14, pady=12)
        contenedor.pack(fill="both", expand=True)

        col_izq = tk.Frame(
            contenedor,
            bg=self.c_card_bg,
            highlightbackground=self.c_border,
            highlightthickness=1,
            padx=12,
            pady=12,
        )
        col_izq.pack(side="left", fill="y", padx=(0, 12))

        tk.Label(
            col_izq,
            text="SELECCIONA UN PROGRAMA",
            bg=self.c_card_bg,
            fg=self.c_blue_text,
            font=(FUENTE_UI, 11 if ES_MAC else 10, "bold"),
        ).pack(anchor="w", pady=(0, 8))

        col_der = tk.Frame(
            contenedor,
            bg=self.c_card_bg,
            highlightbackground=self.c_border,
            highlightthickness=1,
            padx=12,
            pady=12,
        )
        col_der.pack(side="right", fill="both", expand=True)

        cab_der = tk.Frame(col_der, bg=self.c_card_bg)
        cab_der.pack(fill="x", pady=(0, 8))

        lbl_prog_sel = tk.Label(
            cab_der,
            text="Programa 1: dy/dx = 4-2*x",
            bg=self.c_card_bg,
            fg=self.c_green_text,
            font=(FUENTE_UI, 12 if ES_MAC else 11, "bold"),
        )
        lbl_prog_sel.pack(side="left")

        ecuacion_seleccionada = tk.StringVar(value=EJEMPLOS_RESUELTOS["Programa 1"])

        btn_cargar_calc = WidgetBoton(
            cab_der,
            text="▶  Cargar y Graficar en Calculadora",
            bg=self.c_green_primary,
            fg="white",
            activebackground=self.c_green_dark,
            activeforeground="white",
            font=(FUENTE_UI, 10 if ES_MAC else 9, "bold"),
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2",
            command=lambda: self._cargar_ejemplo(ecuacion_seleccionada.get(), "edo", "2", win),
        )
        btn_cargar_calc.pack(side="right")

        visor_resuelto = scrolledtext.ScrolledText(
            col_der,
            font=(FUENTE_MONO, 11 if ES_MAC else 10),
            bg=self.c_terminal_bg,
            fg="#ecfdf5",
            relief="flat",
            padx=12,
            pady=10,
            wrap="word",
        )
        visor_resuelto.pack(fill="both", expand=True)

        botones_prog = {}

        def mostrar_programa(nombre_prog):
            ec_str = EJEMPLOS_RESUELTOS[nombre_prog]
            ecuacion_seleccionada.set(ec_str)
            lbl_prog_sel.configure(text=f"{nombre_prog}  •  {ec_str}")

            for k, btn in botones_prog.items():
                if k == nombre_prog:
                    btn.configure(bg=self.c_blue_primary, fg="white", activebackground=self.c_blue_dark)
                else:
                    btn.configure(bg=self.c_blue_soft, fg=self.c_blue_text, activebackground="#bae6fd")

            try:
                proc, _, _ = resolver_edo_con_procedimiento(ec_str, "2")
            except Exception as exc:
                proc = f"Error al resolver {nombre_prog}: {exc}"

            visor_resuelto.configure(state="normal")
            visor_resuelto.delete("1.0", tk.END)
            visor_resuelto.insert("1.0", f"EJEMPLO RESUELTO: {nombre_prog}\nEcuación: {ec_str}\n\n{proc}")
            visor_resuelto.configure(state="disabled")

        for nombre_p, formula_p in EJEMPLOS_RESUELTOS.items():
            card_btn = WidgetBoton(
                col_izq,
                text=f"{nombre_p}\n{formula_p}",
                font=(FUENTE_MONO, 11 if ES_MAC else 10, "bold"),
                bg=self.c_blue_soft,
                fg=self.c_blue_text,
                activebackground="#bae6fd",
                relief="flat",
                justify="left",
                anchor="w",
                width=26,
                padx=12,
                pady=8,
                cursor="hand2",
                command=lambda np_name=nombre_p: mostrar_programa(np_name),
            )
            card_btn.pack(fill="x", pady=4)
            botones_prog[nombre_p] = card_btn

        mostrar_programa("Programa 1")

    # -----------------------------------------------------------------
    # GUÍA INTERACTIVA Y ELABORADA
    # -----------------------------------------------------------------
    def abrir_guia(self):
        win = tk.Toplevel(self.root)
        win.title("Guía Completa de Usuario • CalcEDO Pro")
        win.geometry("760x600")
        win.configure(bg=self.c_bg_app)
        win.transient(self.root)

        top = tk.Frame(win, bg=self.c_header_bg, padx=16, pady=12)
        top.pack(fill="x")
        tk.Label(
            top,
            text="📘  Guía de Uso, Gráficas y Ejemplos Interactivos",
            bg=self.c_header_bg,
            fg="#34d399",
            font=(FUENTE_UI, 15 if ES_MAC else 14, "bold"),
        ).pack(anchor="w")
        tk.Label(
            top,
            text="Consulta cómo ingresar ecuaciones con los botones, interpretar gráficas y probar los 5 programas.",
            bg=self.c_header_bg,
            fg="#e0f2fe",
            font=(FUENTE_UI, 10 if ES_MAC else 9),
        ).pack(anchor="w")

        tk.Frame(win, bg="#10b981", height=3).pack(fill="x")

        style = ttk.Style()
        style.configure("Guide.TNotebook", background=self.c_bg_app)
        style.configure("Guide.TNotebook.Tab", font=(FUENTE_UI, 11 if ES_MAC else 10, "bold"), padding=[12, 6])

        notebook = ttk.Notebook(win, style="Guide.TNotebook")
        notebook.pack(fill="both", expand=True, padx=14, pady=12)

        tab_inicio = tk.Frame(notebook, bg=self.c_card_bg, padx=16, pady=14)
        tab_metodos = tk.Frame(notebook, bg=self.c_card_bg, padx=16, pady=14)
        tab_graficas = tk.Frame(notebook, bg=self.c_card_bg, padx=16, pady=14)
        tab_ejemplos = tk.Frame(notebook, bg=self.c_card_bg, padx=16, pady=14)

        notebook.add(tab_inicio, text="1. Primeros Pasos")
        notebook.add(tab_metodos, text="2. Métodos de EDO")
        notebook.add(tab_graficas, text="3. Gráficas")
        notebook.add(tab_ejemplos, text="4. Programas 1-5")

        self._agregar_texto_guia(
            tab_inicio,
            [
                ("Ingreso exclusivo mediante botones", True),
                (
                    "El teclado físico está bloqueado en la barra de entrada para evitar errores "
                    "de formato. Pulsa los botones de diferenciales (dy, dx, dy/dx), variables "
                    "(x, y, pi, E), funciones (sin, cos, exp, log, sqrt...) y números.\n",
                    False,
                ),
                ("Modos y Ejemplos Resueltos:", True),
                (
                    "• Calculadora Normal: Evalúa expresiones numéricas/algebraicas y grafica "
                    "funciones f(x) con cortes en los ejes.\n"
                    "• Calculadora EDO / Integrales: Resuelve ecuaciones diferenciales paso a paso "
                    "y grafica el mapa de pendientes junto con trayectorias.\n"
                    "• 📚 Ejemplos Resueltos: Permite consultar el desarrollo completo de los "
                    "Programas 1 al 5 y cargarlos en la calculadora con un clic.",
                    False,
                ),
            ],
        )

        self._agregar_texto_guia(
            tab_metodos,
            [
                ("1. Método de Variables Separables", True),
                (
                    "• Coloca automáticamente 'dy/dx = ' al seleccionarlo para que ingreses "
                    "únicamente el lado derecho (ej. 4-2*x o x/y).\n",
                    False,
                ),
                ("2. Método de Ecuaciones Homogéneas", True),
                (
                    "• No coloca 'dy/dx = ' automáticamente. Puedes ingresar la ecuación en forma "
                    "derivada (dy/dx = (x + y)/x) o diferencial ((x + y)*dx - x*dy = 0).\n",
                    False,
                ),
                ("3. Opción 'Ambos'", True),
                (
                    "Evalúa variables separables y homogéneas de forma secuencial.",
                    False,
                ),
            ],
        )

        self._agregar_texto_guia(
            tab_graficas,
            [
                ("Diseño gráfico tipo plano técnico (azul y verde):", True),
                (
                    "• En Calculadora Normal: Muestra la curva en verde menta con resplandor, "
                    "el corte en el eje Y y los diamantes verdes en las raíces reales.\n"
                    "• En Modo EDO: Colorea las flechas de pendiente según su magnitud y traza "
                    "trayectorias desde distintos puntos iniciales.\n",
                    False,
                ),
                ("Mensaje cuando NO tiene gráfica:", True),
                (
                    "Si la expresión es un número constante, no tiene valores reales en el dominio "
                    "o no permite despejar dy/dx, se muestra un aviso explicando por qué no hay gráfica.",
                    False,
                ),
            ],
        )

        tk.Label(
            tab_ejemplos,
            text="Haz clic en 'Probar y Graficar' para cargar cualquiera de los 5 programas:",
            bg=self.c_card_bg,
            fg=self.c_blue_text,
            font=(FUENTE_UI, 11 if ES_MAC else 10, "bold"),
        ).pack(anchor="w", pady=(0, 10))

        for nombre_prog, formula_ej in EJEMPLOS_RESUELTOS.items():
            card_ej = tk.Frame(
                tab_ejemplos,
                bg="#f0fdfa",
                highlightbackground="#99f6e4",
                highlightthickness=1,
                padx=10,
                pady=7,
            )
            card_ej.pack(fill="x", pady=3)

            info_ej = tk.Frame(card_ej, bg="#f0fdfa")
            info_ej.pack(side="left", fill="x", expand=True)

            tk.Label(
                info_ej,
                text=nombre_prog,
                bg="#f0fdfa",
                fg=self.c_green_text,
                font=(FUENTE_UI, 10 if ES_MAC else 9, "bold"),
            ).pack(anchor="w")

            tk.Label(
                info_ej,
                text=f"Ecuación:  {formula_ej}",
                bg="#f0fdfa",
                fg=self.c_blue_text,
                font=(FUENTE_MONO, 11 if ES_MAC else 10, "bold"),
            ).pack(anchor="w")

            WidgetBoton(
                card_ej,
                text="Probar y Graficar",
                bg=self.c_blue_primary,
                fg="white",
                activebackground=self.c_blue_dark,
                font=(FUENTE_UI, 10 if ES_MAC else 9, "bold"),
                relief="flat",
                padx=10,
                pady=5,
                cursor="hand2",
                command=lambda f=formula_ej, w=win: self._cargar_ejemplo(f, "edo", "2", w),
            ).pack(side="right")

    def _agregar_texto_guia(self, parent, bloques):
        txt = scrolledtext.ScrolledText(
            parent,
            font=(FUENTE_UI, 11 if ES_MAC else 10),
            bg=self.c_card_bg,
            fg=self.c_text_main,
            wrap="word",
            relief="flat",
        )
        txt.pack(fill="both", expand=True)
        txt.tag_configure("titulo", font=(FUENTE_UI, 12 if ES_MAC else 11, "bold"), foreground=self.c_blue_text)
        txt.tag_configure("cuerpo", font=(FUENTE_UI, 11 if ES_MAC else 10), foreground=self.c_text_main)

        for contenido, es_titulo in bloques:
            txt.insert(tk.END, contenido + "\n", "titulo" if es_titulo else "cuerpo")

        txt.configure(state="disabled")

    def _cargar_ejemplo(self, formula, modo, metodo, ventana_origen):
        self.modo_var.set(modo)
        self.metodo_var.set(metodo)
        self._actualizar_visibilidad_modo()
        self._set_entrada_texto(formula)
        ventana_origen.destroy()
        self.calcular()


if __name__ == "__main__":
    root = tk.Tk()
    app = CalculadoraApp(root)
    root.mainloop()