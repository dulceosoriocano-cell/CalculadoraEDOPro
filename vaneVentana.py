import tkinter as tk


def mostrar_texto():
	etiqueta.config(text=caja_texto.get())


ventana = tk.Tk()
ventana.title("Mi ventana")
ventana.geometry("360x180")

etiqueta = tk.Label(ventana, text="Escribe algo:")
etiqueta.pack(pady=(20, 10))

caja_texto = tk.Entry(ventana, width=30)
caja_texto.pack(pady=5)

boton = tk.Button(ventana, text="Mostrar texto", command=mostrar_texto)
boton.pack(pady=10)

ventana.mainloop()
