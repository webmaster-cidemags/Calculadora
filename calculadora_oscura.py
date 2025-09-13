import tkinter as tk
from tkinter import ttk
#esta calculadora se hizo con UI usando IA DEEPSEEK
class Calculadora:
    def __init__(self, root):
        self.root = root
        self.root.title("Calculadora")
        self.root.geometry("400x500")
        self.root.minsize(300, 400)  # Permite minimizar
        self.root.state("normal")    # Se puede maximizar con el botón de la ventana

        # Colores para modo claro y oscuro
        self.modo_oscuro = False
        self.colores = {
            "claro": {"bg": "#f0f0f0", "fg": "black", "btn": "#ffffff", "btn_fg": "black"},
            "oscuro": {"bg": "#2b2b2b", "fg": "white", "btn": "#3c3f41", "btn_fg": "white"}
        }

        # Entrada de operaciones
        self.entrada = tk.Entry(root, font=("Segoe UI", 20), borderwidth=5, relief="flat", justify="right")
        self.entrada.pack(fill="both", ipadx=8, ipady=15, padx=10, pady=10)

        # Frame de botones
        self.frame_botones = tk.Frame(root)
        self.frame_botones.pack(expand=True, fill="both")

        # Botón de modo oscuro
        self.boton_modo = tk.Button(root, text="🌙 Modo Oscuro", command=self.toggle_modo, relief="flat")
        self.boton_modo.pack(pady=5)

        # Botones de la calculadora
        botones = [
            ("7",1,0),("8",1,1),("9",1,2),("/",1,3),
            ("4",2,0),("5",2,1),("6",2,2),("*",2,3),
            ("1",3,0),("2",3,1),("3",3,2),("-",3,3),
            ("0",4,0),(".",4,1),("=",4,2),("+",4,3),
            ("C",5,0),("(",5,1),(")",5,2),("%",5,3)
        ]

        for (texto, fila, col) in botones:
            boton = tk.Button(self.frame_botones, text=texto, font=("Segoe UI", 18),
                              command=lambda t=texto: self.click(t))
            boton.grid(row=fila, column=col, sticky="nsew", padx=5, pady=5, ipadx=5, ipady=10)

        # Ajuste dinámico del grid
        for i in range(6):
            self.frame_botones.rowconfigure(i, weight=1)
        for j in range(4):
            self.frame_botones.columnconfigure(j, weight=1)

        self.aplicar_tema()

    def click(self, texto):
        if texto == "=":
            try:
                expresion = self.entrada.get()
                resultado = eval(expresion)
                self.entrada.delete(0, tk.END)
                self.entrada.insert(tk.END, str(resultado))
            except:
                self.entrada.delete(0, tk.END)
                self.entrada.insert(tk.END, "Error")
        elif texto == "C":
            self.entrada.delete(0, tk.END)
        else:
            self.entrada.insert(tk.END, texto)

    def toggle_modo(self):
        self.modo_oscuro = not self.modo_oscuro
        self.aplicar_tema()

    def aplicar_tema(self):
        tema = self.colores["oscuro"] if self.modo_oscuro else self.colores["claro"]

        # Fondo ventana
        self.root.config(bg=tema["bg"])
        self.frame_botones.config(bg=tema["bg"])
        self.entrada.config(bg=tema["btn"], fg=tema["fg"], insertbackground=tema["fg"])

        # Botones
        for widget in self.frame_botones.winfo_children():
            widget.config(bg=tema["btn"], fg=tema["btn_fg"], relief="flat", activebackground="#808080")

        # Botón modo
        self.boton_modo.config(
            bg=tema["btn"], fg=tema["btn_fg"], activebackground="#808080",
            text="🌙 Modo Oscuro" if not self.modo_oscuro else "☀️ Modo Claro"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = Calculadora(root)
    root.mainloop()
