#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Calculadora con interfaz inspirada en la de Windows, hecha en Python (Tkinter + ttk).
- Disposición y atajos de teclado similares a Windows.
- Operaciones básicas, %, √, 1/x, cambio de signo, CE, C, ⌫.
- Memoria: MC, MR, M+, M-, MS.
- Usa `decimal.Decimal` para mayor precisión que float.

Requisitos: Python 3.9+ (Tkinter incluido en la mayoría de instalaciones).

Ejecuta: python calculadora.py
"""

import tkinter as tk
from tkinter import ttk
from decimal import Decimal, getcontext, InvalidOperation

# Configura precisión alta (similar a calculadora clásica)
getcontext().prec = 28

class Calculator(ttk.Frame):
    def __init__(self, master: tk.Tk):
        super().__init__(master, padding=8)
        self.master.title("Calculadora")
        self.master.geometry("360x520")
        self.master.minsize(320, 460)
        self.master.configure(bg="#f3f3f3")
        try:
            self.master.iconbitmap('')  # ignora si no hay icono
        except Exception:
            pass

        # Estado interno
        self.reset_all()
        self.memory = Decimal(0)

        self._build_styles()
        self._build_ui()
        self._bind_keys()

    # -----------------------------------------------------
    # Construcción de UI
    # -----------------------------------------------------
    def _build_styles(self):
        style = ttk.Style()
        # Usa tema disponible
        for theme in ("vista", "xpnative", "clam", "alt", "default"):
            try:
                style.theme_use(theme)
                break
            except Exception:
                continue

        style.configure("Display.TEntry", font=("Segoe UI", 28), padding=8, foreground="#111")
        style.configure("Small.TLabel", font=("Segoe UI", 10), foreground="#666")
        style.configure("Op.TButton", font=("Segoe UI", 13), padding=8)
        style.configure("Num.TButton", font=("Segoe UI", 15, "bold"), padding=8)
        style.configure("Eq.TButton", font=("Segoe UI", 15, "bold"), padding=8)

        # Colores para parecerse a Windows 10/11
        style.map("Op.TButton",
                  background=[("!disabled", "#e6e6e6"), ("pressed", "#d9d9d9"), ("active", "#eeeeee")])
        style.map("Num.TButton",
                  background=[("!disabled", "#ffffff"), ("pressed", "#e9e9e9"), ("active", "#f6f6f6")])
        style.map("Eq.TButton",
                  background=[("!disabled", "#0078d4"), ("pressed", "#0062ad"), ("active", "#1084d6")],
                  foreground=[("!disabled", "white")])

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        for r in range(8):
            self.rowconfigure(r, weight=1)

        # Indicador superior (expresión parcial)
        self.history_var = tk.StringVar(value="")
        history = ttk.Label(self, textvariable=self.history_var, style="Small.TLabel", anchor="e")
        history.grid(row=0, column=0, sticky="ew", pady=(0, 4))

        # Pantalla principal
        self.display_var = tk.StringVar(value="0")
        self.display = ttk.Entry(self, textvariable=self.display_var, justify="right",
                                 style="Display.TEntry", state="readonly")
        self.display.grid(row=1, column=0, sticky="nsew")

        # Contenedor de botones
        btns = ttk.Frame(self)
        btns.grid(row=2, column=0, sticky="nsew", pady=(8, 0))
        for i in range(6):
            btns.columnconfigure(i, weight=1, uniform="col")
        for i in range(5):
            btns.rowconfigure(i, weight=1, uniform="row")

        # Fila de memoria
        mem_buttons = [
            ("MC", self.mem_clear), ("MR", self.mem_recall), ("M+", self.mem_add),
            ("M-", self.mem_sub), ("MS", self.mem_store), ("M▼", self.mem_show)  # M▼ informativo
        ]
        for c, (txt, cmd) in enumerate(mem_buttons):
            self._make_btn(btns, txt, cmd, r=0, c=c, style="Op.TButton")

        # Resto de filas (similar a Win):
        # fila 1 de operaciones
        row1 = [
            ("%", self.percent), ("CE", self.clear_entry), ("C", self.clear_all), ("⌫", self.backspace),
            ("1/x", self.reciprocal), ("√", self.sqrt)
        ]
        for c, (txt, cmd) in enumerate(row1):
            self._make_btn(btns, txt, cmd, r=1, c=c, style="Op.TButton")

        # fila 2
        row2 = [("7", lambda: self.press_digit("7")), ("8", lambda: self.press_digit("8")),
                ("9", lambda: self.press_digit("9")), ("÷", lambda: self.press_op("/")),
                ("(", lambda: self.press_paren("(")), (")", lambda: self.press_paren(")"))]
        for c, (txt, cmd) in enumerate(row2):
            style = "Num.TButton" if txt.isdigit() else "Op.TButton"
            self._make_btn(btns, txt, cmd, r=2, c=c, style=style)

        # fila 3
        row3 = [("4", lambda: self.press_digit("4")), ("5", lambda: self.press_digit("5")),
                ("6", lambda: self.press_digit("6")), ("×", lambda: self.press_op("*")),
                ("±", self.negate), ("^", lambda: self.press_op("**"))]
        for c, (txt, cmd) in enumerate(row3):
            style = "Num.TButton" if txt.isdigit() else "Op.TButton"
            self._make_btn(btns, txt, cmd, r=3, c=c, style=style)

        # fila 4
        row4 = [("1", lambda: self.press_digit("1")), ("2", lambda: self.press_digit("2")),
                ("3", lambda: self.press_digit("3")), ("-", lambda: self.press_op("-")),
                ("%o", self.percent_of), ("x²", self.square)]
        for c, (txt, cmd) in enumerate(row4):
            style = "Num.TButton" if txt.isdigit() else "Op.TButton"
            self._make_btn(btns, txt, cmd, r=4, c=c, style=style)

        # fila 5
        row5 = [("0", lambda: self.press_digit("0")), (".", self.decimal_point),
                ("+", lambda: self.press_op("+")), ("=", self.equals)]

        # Colocar 0 ocupando dos columnas para estilo Windows
        self._make_btn(btns, "0", lambda: self.press_digit("0"), r=5, c=0, cspan=2, style="Num.TButton")
        self._make_btn(btns, ".", self.decimal_point, r=5, c=2, style="Num.TButton")
        self._make_btn(btns, "+", lambda: self.press_op("+"), r=5, c=3, style="Op.TButton")
        self._make_btn(btns, "=", self.equals, r=5, c=4, cspan=2, style="Eq.TButton")

        self.pack(fill="both", expand=True)

    def _make_btn(self, parent, text, cmd, r, c, style="TButton", cspan=1):
        b = ttk.Button(parent, text=text, command=cmd, style=style)
        b.grid(row=r, column=c, columnspan=cspan, sticky="nsew", padx=3, pady=3)
        return b

    def _bind_keys(self):
        # Números y punto
        for ch in "0123456789":
            self.master.bind(ch, lambda e, d=ch: self.press_digit(d))
        self.master.bind(".", lambda e: self.decimal_point())
        self.master.bind(",", lambda e: self.decimal_point())

        # Operadores
        for key, op in [("+", "+"), ("-", "-"), ("*", "*"), ("/", "/")]:
            self.master.bind(key, lambda e, o=op: self.press_op(o))
        self.master.bind("%", lambda e: self.percent())
        self.master.bind("=", lambda e: self.equals())
        self.master.bind("<Return>", lambda e: self.equals())
        self.master.bind("<KP_Enter>", lambda e: self.equals())

        # Edición
        self.master.bind("<BackSpace>", lambda e: self.backspace())
        self.master.bind("<Delete>", lambda e: self.clear_entry())
        self.master.bind("<Escape>", lambda e: self.clear_all())

        # Otros
        self.master.bind("p", lambda e: self.percent())
        self.master.bind("n", lambda e: self.negate())

    # -----------------------------------------------------
    # Lógica de cálculo
    # -----------------------------------------------------
    def reset_all(self):
        self.entry = "0"           # texto que el usuario edita
        self.left = None            # Decimal del operando izquierdo
        self.op = None              # operador pendiente ('+', '-', '*', '/', '**')
        self.just_evaluated = False
        self.history_var = getattr(self, 'history_var', tk.StringVar())
        self.display_var = getattr(self, 'display_var', tk.StringVar(value="0"))

    # Utilidades de formato
    def _sanitize(self, s: str) -> str:
        # Quita ceros a la izquierda, maneja solo un punto
        if s.startswith("00"):
            s = s.lstrip("0")
            if not s:
                s = "0"
        if s.startswith("."):
            s = "0" + s
        return s

    def _to_decimal(self, s: str) -> Decimal:
        try:
            return Decimal(s)
        except InvalidOperation:
            return Decimal(0)

    def _format(self, d: Decimal) -> str:
        # Similar a Windows: sin notación científica hasta 16 dígitos, recorta ceros
        s = format(d.normalize(), 'f')
        if len(s) > 20:
            s = f"{d:.10g}"
        if "." in s:
            s = s.rstrip('0').rstrip('.')
        return s or "0"

    def _update_display(self):
        self.display_var.set(self.entry)

    def press_digit(self, d: str):
        if self.just_evaluated:
            # iniciar nuevo número
            self.entry = "0"
            self.just_evaluated = False
        if self.entry == "0":
            self.entry = d
        else:
            self.entry += d
        self.entry = self._sanitize(self.entry)
        self._update_display()

    def decimal_point(self):
        if self.just_evaluated:
            self.entry = "0"
            self.just_evaluated = False
        if "." not in self.entry:
            self.entry += "."
        self._update_display()

    def press_op(self, op: str):
        try:
            current = self._to_decimal(self.entry)
        except InvalidOperation:
            return
        if self.left is not None and self.op is not None and not self.just_evaluated:
            # encadenar operación
            self.left = self._apply_op(self.left, current, self.op)
        else:
            self.left = current
        self.op = op
        self.history_var.set(f"{self._format(self.left)} {self._op_symbol(op)}")
        self.entry = "0"
        self.just_evaluated = False
        self._update_display()

    def _op_symbol(self, op: str) -> str:
        return {"+":"+", "-":"-", "*":"×", "/":"÷", "**":"^"}.get(op, op)

    def equals(self):
        right = self._to_decimal(self.entry)
        if self.op is None:
            # evaluar paréntesis o número puro
            self.history_var.set("")
            self.just_evaluated = True
            self._update_display()
            return
        try:
            result = self._apply_op(self.left, right, self.op)
        except ZeroDivisionError:
            self._show_error("No se puede dividir entre cero")
            return
        self.history_var.set(f"{self._format(self.left)} {self._op_symbol(self.op)} {self._format(right)} =")
        self.entry = self._format(result)
        self.left = result
        self.op = None
        self.just_evaluated = True
        self._update_display()

    def _apply_op(self, a: Decimal, b: Decimal, op: str) -> Decimal:
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            if b == 0:
                raise ZeroDivisionError
            return a / b
        if op == "**":
            # potencia (entera si b es entero; de lo contrario intenta con exp natural)
            try:
                if b == int(b):
                    return a ** int(b)
            except Exception:
                pass
            # fallback exponenciación Decimal -> puede ser costosa
            return a.__pow__(b)
        raise ValueError("Operador no soportado")

    # Funciones unarias
    def negate(self):
        try:
            val = self._to_decimal(self.entry)
            self.entry = self._format(-val)
            self._update_display()
        except Exception:
            pass

    def sqrt(self):
        try:
            val = self._to_decimal(self.entry)
            if val < 0:
                self._show_error("Raíz de negativo")
                return
            self.entry = self._format(val.sqrt())
            self.just_evaluated = True
            self._update_display()
        except Exception:
            self._show_error("Entrada inválida")

    def square(self):
        try:
            val = self._to_decimal(self.entry)
            self.entry = self._format(val * val)
            self.just_evaluated = True
            self._update_display()
        except Exception:
            self._show_error("Entrada inválida")

    def reciprocal(self):
        try:
            val = self._to_decimal(self.entry)
            if val == 0:
                self._show_error("No se puede dividir entre cero")
                return
            self.entry = self._format(Decimal(1) / val)
            self.just_evaluated = True
            self._update_display()
        except Exception:
            self._show_error("Entrada inválida")

    def percent(self):
        # % al estilo Windows: si hay a (left) y op, retorna a*(b/100); si no, divide entre 100
        b = self._to_decimal(self.entry)
        if self.left is not None and self.op is not None:
            result = self.left * (b / Decimal(100))
            self.entry = self._format(result)
        else:
            self.entry = self._format(b / Decimal(100))
        self._update_display()

    def percent_of(self):
        # %o: "x es qué % de y"? Aquí implementamos a% de b cuando no hay op
        # Si hay left/op, actúa igual que percent (alias)
        if self.left is not None and self.op is not None:
            return self.percent()
        parts = self.entry.split()
        try:
            val = self._to_decimal(self.entry)
            self.entry = self._format(val / Decimal(100))
            self._update_display()
        except Exception:
            pass

    # Edición
    def clear_entry(self):
        self.entry = "0"
        self._update_display()

    def clear_all(self):
        self.reset_all()
        self.history_var.set("")
        self._update_display()

    def backspace(self):
        if self.just_evaluated:
            self.entry = "0"
            self.just_evaluated = False
        else:
            self.entry = self.entry[:-1] if len(self.entry) > 1 else "0"
        self._update_display()

    # Memoria
    def mem_clear(self):
        self.memory = Decimal(0)
        self._flash_status("Memoria borrada")

    def mem_recall(self):
        self.entry = self._format(self.memory)
        self._update_display()

    def mem_add(self):
        self.memory += self._to_decimal(self.entry)
        self._flash_status("M+")

    def mem_sub(self):
        self.memory -= self._to_decimal(self.entry)
        self._flash_status("M-")

    def mem_store(self):
        self.memory = self._to_decimal(self.entry)
        self._flash_status("MS")

    def mem_show(self):
        # Solo muestra en la barra de historial
        self.history_var.set(f"M: {self._format(self.memory)}")

    # Mensajes
    def _show_error(self, msg: str):
        self.history_var.set(msg)
        self.entry = "0"
        self._update_display()

    def _flash_status(self, msg: str):
        self.history_var.set(msg)
        self.after(1200, lambda: self.history_var.set(""))

    # Extras
    def press_paren(self, par: str):
        # Paréntesis visuales (no evaluamos expresión entre paréntesis de momento)
        # Esta función es decorativa para mantener parecidos de UI.
        self._flash_status("Paréntesis no soportados en esta versión")


def main():
    root = tk.Tk()
    app = Calculator(root)
    app.mainloop()


if __name__ == "__main__":
    main()
