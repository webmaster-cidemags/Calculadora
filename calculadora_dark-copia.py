import tkinter as tk
from tkinter import StringVar

# Colores para modo claro y oscuro
LIGHT_BG = "#f0f0f0"
LIGHT_BTN = "#ffffff"
LIGHT_TEXT = "#000000"

DARK_BG = "#2e2e2e"
DARK_BTN = "#4d4d4d"
DARK_TEXT = "#ffffff"

class Calculadora:
    def __init__(self, root):
        self.root = root
        self.root.title("Calculadora")
        self.root.geometry("320x420")

        # ✅ Ahora permitimos maximizar y redimensionar
        self.root.resizable(True, True)

        # Estado del modo (True = oscuro, False = claro)
        self.dark_mode = False

        # Variable para la expresión
        self.expresion = ""
        self.input_text = StringVar()

        # Frame principal
        self.frame = tk.Frame(self.root, bg=LIGHT_BG)
        self.frame.pack(expand=True, fill="both")

        # Pantalla de la calculadora
        self.input_frame = tk.Frame(self.frame, bg=LIGHT_BG)
        self.input_frame.pack(side="top", fill="x")

        self.input_field = tk.Entry(
            self.input_frame,
            font=("Arial", 20),
            textvariable=self.input_text,
            bd=5,
            relief="flat",
            justify="right",
            bg=LIGHT_BTN,
            fg=LIGHT_TEXT
        )
        self.input_field.grid(row=0, column=0, ipady=15, padx=10, pady=10, sticky="we")

        # Botón modo oscuro
        self.dark_button = tk.Button(
            self.input_frame,
            text="🌙",
            command=self.toggle_dark_mode,
            font=("Arial", 12),
            bd=0,
            bg=LIGHT_BG
        )
        self.dark_button.grid(row=0, column=1, padx=5)

        # Frame de botones
        self.btns_frame = tk.Frame(self.frame, bg=LIGHT_BG)
        self.btns_frame.pack(expand=True, fill="both")

        # Diseño de botones
        botones = [
            ("C", 1, 0), ("←", 1, 1), ("/", 1, 2), ("*", 1, 3),
            ("7", 2, 0), ("8", 2, 1), ("9", 2, 2), ("-", 2, 3),
            ("4", 3, 0), ("5", 3, 1), ("6", 3, 2), ("+", 3, 3),
            ("1", 4, 0), ("2", 4, 1), ("3", 4, 2), ("=", 4, 3),
            ("0", 5, 0), (".", 5, 1),
        ]

        for (text, row, col) in botones:
            self.crear_boton(text, row, col)

        # ✅ Que la grilla de botones se expanda al maximizar
        for i in range(6):
            self.btns_frame.rowconfigure(i, weight=1)
        for j in range(4):
            self.btns_frame.columnconfigure(j, weight=1)

    def crear_boton(self, text, row, col):
        b = tk.Button(
            self.btns_frame,
            text=text,
            font=("Arial", 14),
            bd=0,
            relief="ridge",
            bg=LIGHT_BTN,
            fg=LIGHT_TEXT,
            command=lambda t=text: self.click(t)
        )
        b.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
        return b

    def click(self, item):
        if item == "C":
            self.expresion = ""
        elif item == "←":
            self.expresion = self.expresion[:-1]
        elif item == "=":
            try:
                self.expresion = str(eval(self.expresion))
            except:
                self.expresion = "Error"
        else:
            self.expresion += str(item)

        self.input_text.set(self.expresion)

    def toggle_dark_mode(self):
        self.dark_mode = not self.dark_mode
        if self.dark_mode:
            bg, btn, text = DARK_BG, DARK_BTN, DARK_TEXT
            self.dark_button.config(text="☀️")
        else:
            bg, btn, text = LIGHT_BG, LIGHT_BTN, LIGHT_TEXT
            self.dark_button.config(text="🌙")

        # Aplicar colores a los elementos
        self.frame.config(bg=bg)
        self.input_frame.config(bg=bg)
        self.btns_frame.config(bg=bg)
        self.input_field.config(bg=btn, fg=text, insertbackground=text)
        self.dark_button.config(bg=bg, fg=text)

        for widget in self.btns_frame.winfo_children():
            widget.config(bg=btn, fg=text)


if __name__ == "__main__":
    root = tk.Tk()
    app = Calculadora(root)
    root.mainloop()
