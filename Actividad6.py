"""Agenda de contactos"""

import os
import tkinter as tk
from tkinter import ttk, messagebox

ARCHIVO = "contactos.txt"
SEPARADOR = ","


class Contacto:

    def __init__(self, nombre: str, telefono: str):
        self.nombre = nombre
        self.telefono = telefono

    def a_linea(self) -> str:
        return f"{self.nombre}{SEPARADOR}{self.telefono}"

    @staticmethod
    def desde_linea(linea: str) -> "Contacto":
        nombre, telefono = linea.strip().split(SEPARADOR, 1)
        return Contacto(nombre, telefono)


class ContactoRepositorio:
    """Maneja el archivo de texto: Create, Read, Update, Delete."""

    def __init__(self, ruta: str = ARCHIVO):
        self.ruta = ruta
        if not os.path.exists(self.ruta):
            open(self.ruta, "w", encoding="utf-8").close()

    def leer(self) -> list[Contacto]:  # READ
        with open(self.ruta, "r", encoding="utf-8") as f:
            return [Contacto.desde_linea(l) for l in f if l.strip()]

    def _guardar_todos(self, contactos: list[Contacto]) -> None:
        with open(self.ruta, "w", encoding="utf-8") as f:
            for c in contactos:
                f.write(c.a_linea() + "\n")

    def existe(self, nombre: str) -> bool:
        return any(c.nombre.lower() == nombre.lower() for c in self.leer())

    def crear(self, contacto: Contacto) -> None:  # Create
        if self.existe(contacto.nombre):
            raise ValueError("Ya existe un contacto con ese nombre.")
        with open(self.ruta, "a", encoding="utf-8") as f:
            f.write(contacto.a_linea() + "\n")

    def actualizar(self, nombre_original: str, nuevo: Contacto) -> None:  # Update
        contactos = self.leer()
        for i, c in enumerate(contactos):
            if c.nombre.lower() == nombre_original.lower():
                contactos[i] = nuevo
                self._guardar_todos(contactos)
                return
        raise ValueError("El contacto no existe.")

    def eliminar(self, nombre: str) -> None:  # Delete
        contactos = self.leer()
        restantes = [c for c in contactos if c.nombre.lower() != nombre.lower()]
        if len(restantes) == len(contactos):
            raise ValueError("El contacto no existe.")
        self._guardar_todos(restantes)


class App(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Agenda de Contactos")
        self.geometry("520x420")
        self.repo = ContactoRepositorio()
        self.nombre_seleccionado = None
        self._construir()
        self.leer()

    def _construir(self):
        form = ttk.LabelFrame(self, text="Formulario", padding=10)
        form.pack(fill="x", padx=10, pady=10)

        ttk.Label(form, text="Nombre:").grid(row=0, column=0, sticky="w")
        self.var_nombre = tk.StringVar()
        ttk.Entry(form, textvariable=self.var_nombre, width=35).grid(row=0, column=1, padx=5, pady=3)

        ttk.Label(form, text="Teléfono:").grid(row=1, column=0, sticky="w")
        self.var_telefono = tk.StringVar()
        ttk.Entry(form, textvariable=self.var_telefono, width=35).grid(row=1, column=1, padx=5, pady=3)

        botones = ttk.Frame(self)
        botones.pack(pady=5)
        for texto, comando in [("Create", self.crear), ("Read", self.leer),
                               ("Update", self.actualizar), ("Delete", self.eliminar)]:
            ttk.Button(botones, text=texto, width=12, command=comando).pack(side="left", padx=5)

        self.tabla = ttk.Treeview(self, columns=("nombre", "telefono"), show="headings", height=10)
        self.tabla.heading("nombre", text="Nombre")
        self.tabla.heading("telefono", text="Teléfono")
        self.tabla.pack(fill="both", expand=True, padx=10, pady=10)
        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar)

    def _al_seleccionar(self, _evento):
        sel = self.tabla.selection()
        if sel:
            nombre, telefono = self.tabla.item(sel[0], "values")
            self.nombre_seleccionado = nombre
            self.var_nombre.set(nombre)
            self.var_telefono.set(telefono)

    def _leer_formulario(self):
        nombre = self.var_nombre.get().strip()
        telefono = self.var_telefono.get().strip()
        if not nombre or not telefono:
            raise ValueError("Completa nombre y teléfono.")
        if SEPARADOR in nombre or SEPARADOR in telefono:
            raise ValueError(f"No se permite el carácter '{SEPARADOR}'.")
        return Contacto(nombre, telefono)

    def _limpiar(self):
        self.var_nombre.set("")
        self.var_telefono.set("")
        self.nombre_seleccionado = None

    def _ejecutar(self, accion, mensaje):
        try:
            accion()
            self._limpiar()
            self.leer()
            messagebox.showinfo("Éxito", mensaje)
        except (ValueError, OSError) as e:
            messagebox.showerror("Error", str(e))

    def crear(self):
        self._ejecutar(lambda: self.repo.crear(self._leer_formulario()), "Contacto creado.")

    def leer(self):
        self.tabla.delete(*self.tabla.get_children())
        try:
            for c in self.repo.leer():
                self.tabla.insert("", "end", values=(c.nombre, c.telefono))
        except OSError as e:
            messagebox.showerror("Error", str(e))

    def actualizar(self):
        if not self.nombre_seleccionado:
            messagebox.showwarning("Atención", "Selecciona un contacto de la tabla.")
            return
        self._ejecutar(lambda: self.repo.actualizar(self.nombre_seleccionado, self._leer_formulario()),
                       "Contacto actualizado.")

    def eliminar(self):
        if not self.nombre_seleccionado:
            messagebox.showwarning("Atención", "Selecciona un contacto de la tabla.")
            return
        if messagebox.askyesno("Confirmar", f"¿Eliminar a {self.nombre_seleccionado}?"):
            self._ejecutar(lambda: self.repo.eliminar(self.nombre_seleccionado), "Contacto eliminado.")


if __name__ == "__main__":
    App().mainloop()