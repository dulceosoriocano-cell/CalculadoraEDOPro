import re
import tkinter as tk
from tkinter import ttk, scrolledtext
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)


class CalculadoraMultimodo:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Calculadora Multimodo — Normal y EDO")
        self.root.geometry("1020x720")
        self.root.minsize(920, 640)
        self.root.configure(bg="#11151c")

        self.x, self.y = sp.symbols("x y")
        self.C = sp.Symbol("C")
        self.transformations = standard_transformations + (
            implicit_multiplication_application,
            convert_xor,
        )

        self.modo_var = tk.StringVar(value="edo")
        self.metodo_edo_var = tk.StringVar(value="homogeneas")
        self.cambio_homog_var = tk.StringVar(value="y_sobre_x")

        self._configurar_estilos()
        self._construir_interfaz()
        self._actualizar_modo()

    def _configurar_estilos(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")

        style.configure("App.TFrame", background="#11151c")
        style.configure("Card.TFrame", background="#1a202c")
        style.configure(
            "Title.TLabel",
            background="#11151c",
            foreground="#f8fafc",
            font=("Segoe UI", 15, "bold"),
        )
        style.configure(
            "Section.TLabel",
            background="#1a202c",
            foreground="#e2e8f0",
            font=("Segoe UI", 10, "bold"),
        )
        style.configure(
            "Hint.TLabel",
            background="#1a202c",
            foreground="#94a3b8",
            font=("Segoe UI", 9),
        )
        style.configure(
            "Pill.TRadiobutton",
            background="#242c3d",
            foreground="#cbd5e1",
            font=("Segoe UI", 9, "bold"),
            padding=(10, 6),
        )
        style.map(
            "Pill.TRadiobutton",
            background=[("selected", "#2563eb")],
            foreground=[("selected", "#ffffff")],
        )
        style.configure(
            "SubPill.TRadiobutton",
            background="#242c3d",
            foreground="#cbd5e1",
            font=("Segoe UI", 9, "bold"),
            padding=(10, 6),
        )
        style.map(
            "SubPill.TRadiobutton",
            background=[
                ("disabled", "#181e29"),
                ("selected", "#0d9488"),
            ],
            foreground=[
                ("disabled", "#475569"),
                ("selected", "#ffffff"),
            ],
        )

    def _construir_interfaz(self):
        root_pad = ttk.Frame(self.root, style="App.TFrame", padding=12)
        root_pad.pack(fill=tk.BOTH, expand=True)

        top_bar = ttk.Frame(root_pad, style="App.TFrame")
        top_bar.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(
            top_bar,
            text="Calculadora: Modo Normal y Ecuaciones Diferenciales (EDO)",
            style="Title.TLabel",
        ).pack(side=tk.LEFT)

        cols = ttk.Frame(root_pad, style="App.TFrame")
        cols.pack(fill=tk.BOTH, expand=True)
        cols.columnconfigure(0, weight=5, uniform="cols")
        cols.columnconfigure(1, weight=4, uniform="cols")
        cols.rowconfigure(0, weight=1)

        left_col = ttk.Frame(cols, style="App.TFrame")
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        right_col = ttk.Frame(cols, style="App.TFrame")
        right_col.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        self._construir_columna_izquierda(left_col)
        self._construir_columna_derecha(right_col)

    def _construir_columna_izquierda(self, parent):
        mode_card = ttk.Frame(parent, style="Card.TFrame", padding=10)
        mode_card.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(mode_card, text="1. Modo de trabajo", style="Section.TLabel").pack(
            anchor="w", pady=(0, 6)
        )

        modes_row = ttk.Frame(mode_card, style="Card.TFrame")
        modes_row.pack(fill=tk.X)
        for label, val in [
            ("Calculadora Normal", "normal"),
            ("Ecuaciones Diferenciales (EDO)", "edo"),
        ]:
            ttk.Radiobutton(
                modes_row,
                text=label,
                value=val,
                variable=self.modo_var,
                style="Pill.TRadiobutton",
                command=self._actualizar_modo,
            ).pack(side=tk.LEFT, padx=(0, 8))

        self.edo_opts = ttk.Frame(mode_card, style="Card.TFrame")
        self.edo_opts.pack(fill=tk.X, pady=(10, 0))

        metodo_row = ttk.Frame(self.edo_opts, style="Card.TFrame")
        metodo_row.pack(fill=tk.X)
        ttk.Label(metodo_row, text="Método EDO:", style="Section.TLabel").pack(
            side=tk.LEFT, padx=(0, 8)
        )
        ttk.Radiobutton(
            metodo_row,
            text="Variables Separables",
            value="separables",
            variable=self.metodo_edo_var,
            style="Pill.TRadiobutton",
            command=self._actualizar_subopciones_edo,
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Radiobutton(
            metodo_row,
            text="Homogéneas (1er orden)",
            value="homogeneas",
            variable=self.metodo_edo_var,
            style="Pill.TRadiobutton",
            command=self._actualizar_subopciones_edo,
        ).pack(side=tk.LEFT)

        self.homog_sub_row = ttk.Frame(self.edo_opts, style="Card.TFrame")
        self.homog_sub_row.pack(fill=tk.X, pady=(8, 0))

        self.lbl_cambio = ttk.Label(
            self.homog_sub_row, text="Cambio de variable:", style="Section.TLabel"
        )
        self.lbl_cambio.pack(side=tk.LEFT, padx=(0, 8))

        self.rb_yx = ttk.Radiobutton(
            self.homog_sub_row,
            text="u = y/x  (y = u·x)",
            value="y_sobre_x",
            variable=self.cambio_homog_var,
            style="SubPill.TRadiobutton",
        )
        self.rb_yx.pack(side=tk.LEFT, padx=(0, 6))

        self.rb_xy = ttk.Radiobutton(
            self.homog_sub_row,
            text="u = x/y  (x = u·y)",
            value="x_sobre_y",
            variable=self.cambio_homog_var,
            style="SubPill.TRadiobutton",
        )
        self.rb_xy.pack(side=tk.LEFT)

        input_card = ttk.Frame(parent, style="Card.TFrame", padding=10)
        input_card.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(
            input_card, text="2. Expresión o ecuación", style="Section.TLabel"
        ).pack(anchor="w")
        self.lbl_hint = ttk.Label(input_card, text="", style="Hint.TLabel")
        self.lbl_hint.pack(anchor="w", pady=(2, 6))

        self.entrada_var = tk.StringVar()
        self.entry_main = tk.Entry(
            input_card,
            textvariable=self.entrada_var,
            bg="#0d1117",
            fg="#38bdf8",
            insertbackground="#38bdf8",
            font=("Consolas", 14, "bold"),
            relief=tk.FLAT,
        )
        self.entry_main.pack(fill=tk.X, ipady=7)
        self.entry_main.bind("<Return>", lambda _e: self.calcular())
        self.entry_main.focus_set()

        out_card = ttk.Frame(parent, style="Card.TFrame", padding=10)
        out_card.pack(fill=tk.BOTH, expand=True)

        out_header = ttk.Frame(out_card, style="Card.TFrame")
        out_header.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(
            out_header, text="3. Resultado matemático", style="Section.TLabel"
        ).pack(side=tk.LEFT)
        tk.Button(
            out_header,
            text="Copiar resultado",
            bg="#242c3d",
            fg="#e2e8f0",
            activebackground="#334155",
            activeforeground="#ffffff",
            font=("Segoe UI", 8, "bold"),
            relief=tk.FLAT,
            padx=8,
            pady=3,
            command=self._copiar_resultado,
        ).pack(side=tk.RIGHT)

        self.salida_txt = scrolledtext.ScrolledText(
            out_card,
            bg="#0d1117",
            fg="#e2e8f0",
            font=("Cambria Math", 12),
            relief=tk.FLAT,
            wrap=tk.WORD,
            state=tk.DISABLED,
        )
        self.salida_txt.pack(fill=tk.BOTH, expand=True)
        self.salida_txt.tag_config("ok", foreground="#4ade80")
        self.salida_txt.tag_config("err", foreground="#f87171")

    def _construir_columna_derecha(self, parent):
        pad_card = ttk.Frame(parent, style="Card.TFrame", padding=10)
        pad_card.pack(fill=tk.BOTH, expand=True)

        ttk.Label(pad_card, text="Teclado matemático", style="Section.TLabel").pack(
            anchor="w", pady=(0, 8)
        )

        grid_frame = tk.Frame(pad_card, bg="#1a202c")
        grid_frame.pack(fill=tk.BOTH, expand=True)

        botones = [
            [
                ("x", "x", "var"),
                ("y", "y", "var"),
                ("dy", "dy", "diff"),
                ("dx", "dx", "diff"),
                ("= 0", " = 0", "diff"),
            ],
            [
                ("sin", "sin(", "func"),
                ("cos", "cos(", "func"),
                ("tan", "tan(", "func"),
                ("atan", "atan(", "func"),
                ("=", "=", "var"),
            ],
            [
                ("exp", "exp(", "func"),
                ("ln", "ln(", "func"),
                ("√", "sqrt(", "func"),
                ("|u|", "abs(", "func"),
                ("xⁿ", "^", "func"),
            ],
            [
                ("7", "7", "num"),
                ("8", "8", "num"),
                ("9", "9", "num"),
                ("÷", "/", "op"),
                ("⌫", "BACK", "warn"),
            ],
            [
                ("4", "4", "num"),
                ("5", "5", "num"),
                ("6", "6", "num"),
                ("×", "*", "op"),
                ("C", "CLEAR", "danger"),
            ],
            [
                ("1", "1", "num"),
                ("2", "2", "num"),
                ("3", "3", "num"),
                ("−", "-", "op"),
                ("(", "(", "op"),
            ],
            [
                ("0", "0", "num"),
                (".", ".", "num"),
                ("π", "pi", "func"),
                ("+", "+", "op"),
                (")", ")", "op"),
            ],
            [
                ("e", "e", "func"),
                ("y/x", "(y/x)", "var"),
                ("x/y", "(x/y)", "var"),
                ("dy/dx", "dy/dx", "diff"),
                ("CALC", "CALC", "ok"),
            ],
        ]

        estilos_btn = {
            "var": ("#263042", "#f8fafc"),
            "diff": ("#1e3a5f", "#f8fafc"),
            "func": ("#252d3d", "#93c5fd"),
            "num": ("#2e384b", "#f1f5f9"),
            "op": ("#263042", "#e2e8f0"),
            "warn": ("#b45309", "#ffffff"),
            "danger": ("#b91c1c", "#ffffff"),
            "ok": ("#15803d", "#ffffff"),
        }

        num_filas = len(botones)
        num_cols = len(botones[0])

        for r in range(num_filas):
            grid_frame.rowconfigure(r, weight=1, uniform="key_rows")
        for c in range(num_cols):
            grid_frame.columnconfigure(c, weight=1, uniform="key_cols")

        for r, fila in enumerate(botones):
            for c, (lbl, accion, tipo) in enumerate(fila):
                bg, fg = estilos_btn[tipo]
                if accion == "CALC":
                    cmd = self.calcular
                elif accion == "CLEAR":
                    cmd = self.limpiar
                elif accion == "BACK":
                    cmd = self.retroceder
                else:
                    cmd = lambda v=accion: self._insertar(v)

                btn = tk.Button(
                    grid_frame,
                    text=lbl,
                    bg=bg,
                    fg=fg,
                    activebackground="#475569",
                    activeforeground="#ffffff",
                    font=("Segoe UI", 10, "bold"),
                    relief=tk.FLAT,
                    command=cmd,
                )
                btn.grid(row=r, column=c, sticky="nsew", padx=2, pady=2)

    def _actualizar_modo(self):
        modo = self.modo_var.get()
        if modo == "normal":
            self.edo_opts.pack_forget()
            self.lbl_hint.config(
                text="Ej.: sin(pi/3) + sqrt(2)^2, 2*x + 5 = 11, exp(2) - 1"
            )
        else:
            self.edo_opts.pack(fill=tk.X, pady=(10, 0))
            self._actualizar_subopciones_edo()
            self.lbl_hint.config(
                text="Ej.: (x + y)*dx - x*dy = 0, (x^2 + y^2)*dx - 2*x*y*dy = 0, dy/dx = tan(y/x)"
            )

    def _actualizar_subopciones_edo(self):
        es_homog = self.metodo_edo_var.get() == "homogeneas"
        estado = "normal" if es_homog else "disabled"
        self.rb_yx.config(state=estado)
        self.rb_xy.config(state=estado)

    def _insertar(self, texto: str):
        pos = self.entry_main.index(tk.INSERT)
        self.entry_main.insert(pos, texto)
        self.entry_main.focus_set()

    def limpiar(self):
        self.entrada_var.set("")
        self.entry_main.focus_set()

    def retroceder(self):
        if self.entrada_var.get():
            pos = self.entry_main.index(tk.INSERT)
            if pos > 0:
                self.entry_main.delete(pos - 1)
        self.entry_main.focus_set()

    def _escribir_salida(self, texto: str, tag: str = "ok"):
        self.salida_txt.config(state=tk.NORMAL)
        self.salida_txt.delete("1.0", tk.END)
        self.salida_txt.insert(tk.END, texto, tag)
        self.salida_txt.config(state=tk.DISABLED)

    def _copiar_resultado(self):
        contenido = self.salida_txt.get("1.0", tk.END).strip()
        if contenido:
            self.root.clipboard_clear()
            self.root.clipboard_append(contenido)

    def _fmt_mat(self, expr) -> str:
        s = str(sp.simplify(expr))
        s = re.sub(r"\blog\(", "ln(", s)
        s = re.sub(r"\bexp\(([^()]+)\)", r"e^(\1)", s)
        s = s.replace("**", "^")
        s = s.replace("*", "·")
        return s

    def _expandir_logaritmos_xy(self, expr):
        """Descompone ln(y/x) -> ln(y) - ln(x), ln(x*y) -> ln(x) + ln(y), etc."""
        xp = sp.Symbol("_xp", positive=True)
        yp = sp.Symbol("_yp", positive=True)
        temp = expr.subs({self.x: xp, self.y: yp})
        temp = sp.expand_log(temp, force=True)
        return temp.subs({xp: self.x, yp: self.y})

    def _separar_lados_finales(self, expr_izq, expr_der):
        """
        Separa la ecuación final para que en el lado izquierdo queden
        exclusivamente términos en 'y' y en el lado derecho términos en 'x' y 'C'.
        """
        ecuacion_cero = sp.expand(
            self._expandir_logaritmos_xy(expr_izq)
            - self._expandir_logaritmos_xy(expr_der)
            - self.C
        )

        # 1. Intentar separar aditivamente: F(y) = G(x) + C
        lhs_terms = []
        rhs_terms = []
        hay_acoplado = False

        for term in sp.Add.make_args(ecuacion_cero):
            syms = term.free_symbols
            if self.y in syms and self.x not in syms:
                lhs_terms.append(term)
            elif self.x in syms and self.y not in syms:
                rhs_terms.append(-term)
            elif self.y not in syms and self.x not in syms:
                # Constantes y C van al lado derecho
                rhs_terms.append(-term)
            else:
                hay_acoplado = True
                lhs_terms.append(term)

        lhs_expr = sp.simplify(sum(lhs_terms, sp.Integer(0)))
        rhs_expr = sp.simplify(sum(rhs_terms, sp.Integer(0)))

        # 2. Si quedaron términos acoplados (ej. y/x = ln(x) + C o y*x = C),
        #    intentamos despejar y en función de (x, C) o separar factores de y y x.
        if hay_acoplado:
            # Caso A: producto/cociente puro f(y)*g(x) = rhs_expr (ej. y/x = ln(x) + C)
            numer, denom = sp.fraction(sp.together(lhs_expr))
            factores_num = sp.Mul.make_args(sp.factor(numer))
            factores_den = sp.Mul.make_args(sp.factor(denom))

            solo_y_num = [f for f in factores_num if f.free_symbols <= {self.y}]
            solo_x_num = [
                f for f in factores_num if f.free_symbols <= {self.x} and self.x in f.free_symbols
            ]
            solo_y_den = [f for f in factores_den if f.free_symbols <= {self.y}]
            solo_x_den = [
                f for f in factores_den if f.free_symbols <= {self.x} and self.x in f.free_symbols
            ]

            resto_num = [
                f
                for f in factores_num
                if f not in solo_y_num and f not in solo_x_num
            ]
            resto_den = [
                f
                for f in factores_den
                if f not in solo_y_den and f not in solo_x_den
            ]

            if not resto_num and not resto_den:
                fy = sp.simplify(
                    sp.Mul(*solo_y_num) / sp.Mul(*solo_y_den)
                    if solo_y_den
                    else sp.Mul(*solo_y_num)
                )
                gx = sp.simplify(
                    sp.Mul(*solo_x_num) / sp.Mul(*solo_x_den)
                    if solo_x_den
                    else sp.Mul(*solo_x_num)
                )
                nuevo_lhs = fy
                nuevo_rhs = sp.simplify(rhs_expr / gx)
                if (
                    self.x not in nuevo_lhs.free_symbols
                    and self.y not in nuevo_rhs.free_symbols
                ):
                    return f"{self._fmt_mat(nuevo_lhs)} = {self._fmt_mat(nuevo_rhs)}"

            # Caso B: intentar despejar 'y' explícitamente con SymPy
            try:
                sols_y = sp.solve(sp.Eq(lhs_expr, rhs_expr), self.y)
                validas = [
                    s for s in sols_y if self.y not in s.free_symbols
                ]
                if validas:
                    return "\n   ".join(
                        f"y = {self._fmt_mat(s)}" for s in validas
                    )
            except Exception:
                pass

        lhs_str = self._fmt_mat(lhs_expr) if lhs_expr != 0 else "0"
        rhs_str = self._fmt_mat(rhs_expr) if rhs_expr != 0 else "0"
        return f"{lhs_str} = {rhs_str}"

    def _preprocesar_texto(self, texto: str) -> str:
        t = texto.replace("÷", "/").replace("×", "*").replace("−", "-")
        t = re.sub(r"\be\s*\^\s*\(([^()]+)\)", r"exp(\1)", t)
        t = re.sub(r"\be\s*\^\s*([a-zA-Z0-9_]+)", r"exp(\1)", t)
        t = re.sub(r"\bln\s*\(", "log(", t)
        t = re.sub(r"\)\s*(d[xy])\b", r")*\1", t)
        t = re.sub(r"([a-zA-Z0-9_])\s*(d[xy])\b", r"\1*\2", t)
        return t

    def _parsear(self, texto: str, extra_local: dict | None = None):
        if not texto or not texto.strip():
            raise ValueError("La entrada está vacía. Escribe una expresión o ecuación.")
        limpio = self._preprocesar_texto(texto)
        local = {"x": self.x, "y": self.y, "e": sp.E, "ln": sp.log}
        if extra_local:
            local.update(extra_local)
        return parse_expr(
            limpio,
            local_dict=local,
            transformations=self.transformations,
        )

    def calcular(self):
        raw = self.entrada_var.get().strip()
        modo = self.modo_var.get()
        try:
            if modo == "normal":
                self._resolver_normal(raw)
            else:
                self._resolver_edo(raw)
        except Exception as exc:
            self._escribir_salida(
                f"No se puede resolver:\n{exc}\n\n"
                "Verifica la escritura: usa * para multiplicar, ^ para potencias, "
                "paréntesis completos en funciones (ej. sin(x)) y '=' válido.",
                tag="err",
            )

    def _resolver_normal(self, raw: str):
        if "=" in raw:
            partes = raw.split("=")
            if len(partes) != 2:
                raise ValueError("Solo se permite un signo '='.")
            izq = self._parsear(partes[0])
            der = self._parsear(partes[1])
            sols = sp.solve(sp.Eq(izq, der), dict=True)
            if not sols:
                raise ValueError("No se encontraron soluciones para la ecuación.")
            lineas = ["Soluciones encontradas:"]
            for sol in sols:
                for k, v in sol.items():
                    lineas.append(f"  {k} = {self._fmt_mat(v)}")
            self._escribir_salida("\n".join(lineas), tag="ok")
            return

        expr = self._parsear(raw)
        simp = sp.simplify(expr)
        if simp.is_number:
            num = sp.N(simp, 12)
            self._escribir_salida(
                f"Resultado exacto:\n  {self._fmt_mat(simp)}\n\nValor numérico:\n  {num}",
                tag="ok",
            )
        else:
            self._escribir_salida(
                f"Resultado simplificado:\n  {self._fmt_mat(simp)}", tag="ok"
            )

    def _normalizar_edo(self, raw: str):
        if not raw:
            raise ValueError("Ingresa una ecuación diferencial.")

        texto = raw.replace("÷", "/").replace("×", "*").replace("−", "-")
        texto = re.sub(r"\(?\s*dy\s*\)?\s*/\s*\(?\s*dx\s*\)?", "__DYDX__", texto)
        texto = texto.replace("y'", "__DYDX__")

        if "=" in texto:
            partes = texto.split("=")
            if len(partes) != 2:
                raise ValueError("La ecuación debe tener un único signo '='.")
            izq_s, der_s = partes[0].strip(), partes[1].strip()
            if not izq_s or not der_s:
                raise ValueError("Falta una expresión antes o después de '='.")
        else:
            izq_s, der_s = texto, "0"

        dydx_sym = sp.Symbol("__DYDX__")
        dx_sym = sp.Symbol("dx")
        dy_sym = sp.Symbol("dy")
        local = {"__DYDX__": dydx_sym, "dx": dx_sym, "dy": dy_sym}

        izq = self._parsear(izq_s, local)
        der = self._parsear(der_s, local)
        diff_expr = sp.simplify(izq - der)

        if diff_expr.has(dx_sym) or diff_expr.has(dy_sym):
            if diff_expr.has(dydx_sym):
                raise ValueError(
                    "No mezcles 'dy/dx' con 'dx' o 'dy' sueltos en la misma ecuación."
                )

            numer, denom = sp.fraction(sp.together(diff_expr))
            if denom.has(dx_sym, dy_sym):
                raise ValueError(
                    "Los diferenciales 'dx' y 'dy' no pueden quedar en el denominador "
                    "(usa 'dy/dx' en su lugar)."
                )

            expandida = sp.expand(numer)
            poly_dy = sp.collect(expandida, dy_sym, evaluate=False)
            n_expr = sp.simplify(poly_dy.get(dy_sym, 0))
            resto = sp.simplify(expandida - n_expr * dy_sym)
            poly_dx = sp.collect(sp.expand(resto), dx_sym, evaluate=False)
            m_expr = sp.simplify(poly_dx.get(dx_sym, 0))
            sin_dif = sp.simplify(resto - m_expr * dx_sym)

            if sin_dif != 0:
                raise ValueError(
                    f"El término '{self._fmt_mat(sin_dif)}' no tiene 'dx' ni 'dy' "
                    "(o tiene potencias como dx²). Cada término en forma diferencial "
                    "debe multiplicar a 'dx' o 'dy'."
                )
            if n_expr == 0:
                raise ValueError(
                    "El coeficiente de 'dy' es cero; no se puede formar dy/dx."
                )

            rhs = sp.simplify(-m_expr / n_expr)
            return rhs

        if diff_expr.has(dydx_sym):
            sols = sp.solve(sp.Eq(diff_expr, 0), dydx_sym)
            if not sols:
                raise ValueError("No se pudo despejar dy/dx de la ecuación.")
            rhs = sp.simplify(sols[0])
            if rhs.has(dydx_sym):
                raise ValueError("La ecuación no es de primer orden explícita en dy/dx.")
            return rhs

        raise ValueError(
            "No se detectó 'dy/dx', 'y'' ni diferenciales 'dx' y 'dy' en la ecuación."
        )

    def _es_separable(self, rhs):
        if rhs == 0:
            return True, sp.Integer(0), sp.Integer(1)
        numer, denom = sp.fraction(sp.together(rhs))
        fx = sp.Integer(1)
        gy_num = sp.Integer(1)
        gy_den = sp.Integer(1)

        for f in sp.Mul.make_args(sp.factor(numer)):
            libres = f.free_symbols
            if libres <= {self.x}:
                fx *= f
            elif libres <= {self.y}:
                gy_num *= f
            else:
                return False, None, None

        for f in sp.Mul.make_args(sp.factor(denom)):
            libres = f.free_symbols
            if libres <= {self.x}:
                fx /= f
            elif libres <= {self.y}:
                gy_den *= f
            else:
                return False, None, None

        return True, sp.simplify(fx), sp.simplify(gy_num / gy_den)

    def _es_homogenea(self, rhs):
        t = sp.Dummy("t", positive=True)
        sust = sp.simplify(rhs.subs({self.x: t * self.x, self.y: t * self.y}))
        return sp.simplify(sust - rhs) == 0

    def _resolver_edo(self, raw: str):
        metodo = self.metodo_edo_var.get()
        rhs = self._normalizar_edo(raw)

        if metodo == "separables":
            ok, fx, gy = self._es_separable(rhs)
            if not ok:
                raise ValueError(
                    f"dy/dx = {self._fmt_mat(rhs)} NO es separable en factores de x y de y.\n"
                    "Prueba cambiando a 'Homogéneas (1er orden)' o revisa la ecuación."
                )

            if gy == 0:
                raise ValueError("División por cero en g(y) = 0.")

            lado_y_dif = sp.simplify(1 / gy)
            lado_x_dif = sp.simplify(fx)

            int_y = sp.integrate(lado_y_dif, self.y)
            int_x = sp.integrate(lado_x_dif, self.x)
            if isinstance(int_y, sp.Integral) or isinstance(int_x, sp.Integral):
                raise ValueError(
                    "La ecuación es separable, pero al menos una integral no tiene forma cerrada elemental."
                )

            resultado_separado = self._separar_lados_finales(int_y, int_x)

            lineas = [
                "Método: Variables Separables",
                f"Ecuación estándar:  dy/dx = {self._fmt_mat(rhs)}",
                "",
                "1. Separación de diferenciales:",
                f"   ({self._fmt_mat(lado_y_dif)}) dy = ({self._fmt_mat(lado_x_dif)}) dx",
                "",
                "2. Integración término a término:",
                f"   ∫ ({self._fmt_mat(lado_y_dif)}) dy = ∫ ({self._fmt_mat(lado_x_dif)}) dx",
                "",
                "3. Resultado final (y a la izquierda, x y C a la derecha):",
                f"   {resultado_separado}",
            ]
            self._escribir_salida("\n".join(lineas), tag="ok")

        else:
            if not self._es_homogenea(rhs):
                raise ValueError(
                    f"dy/dx = {self._fmt_mat(rhs)} NO es homogénea de grado cero.\n"
                    "Prueba cambiando a 'Variables Separables' o revisa la ecuación."
                )

            u = sp.Symbol("u")
            cambio = self.cambio_homog_var.get()

            if cambio == "y_sobre_x":
                eq_u = sp.simplify(rhs.subs(self.y, u * self.x) - u)

                if eq_u == 0:
                    lineas = [
                        "Método: Homogéneas de 1er Orden  |  Cambio elegido: u = y/x",
                        f"Ecuación estándar:  dy/dx = {self._fmt_mat(rhs)}",
                        "Sustitución:  y = u·x   ⇒   dy/dx = u + x(du/dx)",
                        "",
                        "Resultado final (variables en lados opuestos):",
                        "   y = C·x",
                    ]
                    self._escribir_salida("\n".join(lineas), tag="ok")
                    return

                lado_u_dif = sp.simplify(1 / eq_u)
                lado_x_dif = sp.simplify(1 / self.x)

                int_u = sp.integrate(lado_u_dif, u)
                int_x = sp.integrate(lado_x_dif, self.x)
                if isinstance(int_u, sp.Integral):
                    raise ValueError(
                        "La ecuación es homogénea, pero la integral en u no tiene forma cerrada elemental."
                    )

                expr_y_final = sp.simplify(int_u.subs(u, self.y / self.x))
                expr_x_final = sp.simplify(int_x)
                resultado_separado = self._separar_lados_finales(
                    expr_y_final, expr_x_final
                )

                lineas = [
                    "Método: Homogéneas de 1er Orden  |  Cambio elegido: u = y/x",
                    f"Ecuación estándar:  dy/dx = {self._fmt_mat(rhs)}",
                    "Sustitución:  y = u·x   ⇒   dy/dx = u + x(du/dx)",
                    "",
                    "1. Separación en u y x:",
                    f"   ({self._fmt_mat(lado_u_dif)}) du = ({self._fmt_mat(lado_x_dif)}) dx",
                    "",
                    "2. Integración en u y x:",
                    f"   {self._fmt_mat(int_u)} = {self._fmt_mat(int_x)} + C",
                    "",
                    "3. Resultado final (y a la izquierda, x y C a la derecha):",
                    f"   {resultado_separado}",
                ]
                self._escribir_salida("\n".join(lineas), tag="ok")

            else:
                if rhs == 0:
                    raise ValueError(
                        "Con dy/dx = 0 no se puede invertir a dx/dy. Selecciona el cambio u = y/x."
                    )
                dx_dy = sp.simplify(1 / rhs)
                eq_u = sp.simplify(dx_dy.subs(self.x, u * self.y) - u)

                if eq_u == 0:
                    lineas = [
                        "Método: Homogéneas de 1er Orden  |  Cambio elegido: u = x/y",
                        f"Forma inversa:  dx/dy = {self._fmt_mat(dx_dy)}",
                        "Sustitución:  x = u·y   ⇒   dx/dy = u + y(du/dy)",
                        "",
                        "Resultado final (variables en lados opuestos):",
                        "   y = C·x",
                    ]
                    self._escribir_salida("\n".join(lineas), tag="ok")
                    return

                lado_u_dif = sp.simplify(1 / eq_u)
                lado_y_dif = sp.simplify(1 / self.y)

                int_u = sp.integrate(lado_u_dif, u)
                int_y = sp.integrate(lado_y_dif, self.y)
                if isinstance(int_u, sp.Integral):
                    raise ValueError(
                        "La ecuación es homogénea, pero la integral en u no tiene forma cerrada elemental."
                    )

                expr_y_final = sp.simplify(-int_y)
                expr_x_final = sp.simplify(-int_u.subs(u, self.x / self.y))
                resultado_separado = self._separar_lados_finales(
                    expr_y_final, expr_x_final
                )

                lineas = [
                    "Método: Homogéneas de 1er Orden  |  Cambio elegido: u = x/y",
                    f"Forma inversa:  dx/dy = {self._fmt_mat(dx_dy)}",
                    "Sustitución:  x = u·y   ⇒   dx/dy = u + y(du/dy)",
                    "",
                    "1. Separación en u y y:",
                    f"   ({self._fmt_mat(lado_u_dif)}) du = ({self._fmt_mat(lado_y_dif)}) dy",
                    "",
                    "2. Integración en u y y:",
                    f"   {self._fmt_mat(int_u)} = {self._fmt_mat(int_y)} + C",
                    "",
                    "3. Resultado final (y a la izquierda, x y C a la derecha):",
                    f"   {resultado_separado}",
                ]
                self._escribir_salida("\n".join(lineas), tag="ok")


if __name__ == "__main__":
    root = tk.Tk()
    app = CalculadoraMultimodo(root)
    root.mainloop()