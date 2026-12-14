import tkinter as tk
from tkinter import ttk, messagebox
import sympy as sp
x, y, C, K = sp.symbols('x y C K')
ejemplos = {
    "Programa 1": "dy/dx = 4-2*x",
    "Programa 2": "dy/dx = 3*x**2/y",
    "Programa 3": "dy/dx = x*(y**2 + 1)",
    "Programa 4": "dy/dx = x/y",
    "Programa 5": "dy/dx = 2*x/y"
}

funciones = {
    'x': x, 'y': y,
    'sin': sp.sin, 'sen': sp.sin,
    'cos': sp.cos, 'tan': sp.tan,
    'exp': sp.exp, 'log': sp.log,
    'sqrt': sp.sqrt, 'pi': sp.pi,
    'E': sp.E
}

def seleccionar(event=None):
    entrada.delete(0, tk.END)
    entrada.insert(0, ejemplos[opcion.get()])
    resultado.delete("1.0", tk.END)
    
def resolver():
    try:
        ecuacion = entrada.get().replace("^", "**")
        partes = ecuacion.split("=")
        if len(partes) != 2 or partes[0].strip().replace(" ", "") != "dy/dx":
            raise ValueError("Escribe dy/dx = expresión")
        expr = sp.sympify(partes[1], locals=funciones)
        pasos = [
            "ECUACIÓN ORIGINAL:",
            "dy/dx = " + sp.sstr(expr),
            ""
        ]
        if not expr.has(y):
            integral = sp.integrate(expr, x)
            pasos += [
                "PASO 1. Integrar ambos lados:",
                "y = ∫(" + sp.sstr(expr) + ") dx",
                "",
                "PASO 2. Resolver la integral:",
                "y = " + sp.sstr(integral) + " + C",
                "",
                "RESULTADO FINAL:",
                "y = " + sp.sstr(integral + C)
            ]
        else:
            separacion = sp.separatevars(expr, symbols=(x, y), dict=True)
            if not isinstance(separacion, dict):
                raise ValueError("No se pueden separar las variables.")
            fx = sp.simplify(
                separacion.get(x, 1) * separacion.get('coeff', 1)
            )
            gy = separacion.get(y, 1)
            izquierda = sp.simplify(1 / gy)
            pasos += [
                "PASO 1. Separar las variables:",
                sp.sstr(izquierda) + " dy = " + sp.sstr(fx) + " dx",
                "",
                "PASO 2. Integrar:",
                "∫(" + sp.sstr(izquierda) + ") dy = ∫(" + sp.sstr(fx) + ") dx",
                ""
            ]
            i1 = sp.integrate(izquierda, y)
            i2 = sp.integrate(fx, x)
            pasos += [
                "PASO 3. Resolver las integrales:",
                sp.sstr(i1) + " = " + sp.sstr(i2) + " + C",
                "",
                "PASO 4. Despejar y:"
            ]
            soluciones = sp.solve(i1 - i2 - C, y)
            if soluciones:
                pasos.append("RESULTADO FINAL:")
                for sol in soluciones:
                    sol = sp.simplify(sol.subs(sp.exp(C), K))
                    pasos.append("y = " + sp.sstr(sol))
            else:
                pasos += [
                    "No se pudo despejar y.",
                    "Solución implícita:",
                    sp.sstr(i1) + " = " + sp.sstr(i2) + " + C"
                ]
        resultado.delete("1.0", tk.END)
        resultado.insert(tk.END, "\n".join(pasos))
    except Exception as error:
        messagebox.showerror("Error", str(error))
ventana = tk.Tk()
ventana.title("Ecuaciones Diferenciales")
ventana.geometry("700x700")
ventana.configure(bg="#051436")
tk.Label(
    ventana,
    text="ECUACIONES DIFERENCIALES",
    font=("BELL MT", 19, "bold"),
    bg="#051436",
    fg="white"
).pack(pady=20)
tk.Label(
    ventana,
    text="Selecciona el programa:",
    font=("BELL MT", 12),
    bg="#051436",
    fg="white"
).pack()
opcion = tk.StringVar(value="Programa 1")
menu = ttk.Combobox(
    ventana,
    textvariable=opcion,
    values=list(ejemplos.keys()),
    state="readonly",
    font=("BELL MT", 12),
    width=30
)
menu.pack(pady=10)
menu.bind("<<ComboboxSelected>>", seleccionar)
tk.Label(
    ventana,
    text="Escribe la ecuación diferencial:",
    font=("BELL MT", 12),
    bg="#051436",
    fg="white"
).pack(pady=10)
entrada = tk.Entry(ventana, font=("BELL MT", 14), width=40)
entrada.pack(pady=5)
entrada.insert(0, ejemplos["Programa 1"])
tk.Button(
    ventana,
    text="RESOLVER",
    font=("BELL MT", 12, "bold"),
    bg="#0d171d",
    fg="white",
    command=resolver,
    width=20
).pack(pady=15)
tk.Label(
    ventana,
    text="PROCEDIMIENTO Y RESULTADO:",
    font=("BELL MT", 12, "bold"),
    bg="#051436",
    fg="white"
).pack(pady=5)
marco = tk.Frame(ventana)
marco.pack(padx=15, pady=5, fill="both", expand=True)
scroll = tk.Scrollbar(marco)
scroll.pack(side="right", fill="y")
resultado = tk.Text(
    marco,
    font=("BELL MT", 12),
    wrap="word",
    yscrollcommand=scroll.set
)
resultado.pack(fill="both", expand=True)
scroll.config(command=resultado.yview)
ventana.mainloop()