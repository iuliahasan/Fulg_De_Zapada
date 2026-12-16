import tkinter as tk
from tkinter import messagebox
from Services.authentication import register

class RegisterWindow:
    def __init__(self, parent=None):
        self.window = tk.Toplevel(parent)
        self.window.title("Fulg de Zapada - Inregistrare")
        self.window.geometry("500x300")
        self.window.grab_set()

        tk.Label(self.window, text="Utilizator").pack(pady=5)
        self.username = tk.Entry(self.window)
        self.username.pack(fill='x', padx=20)

        tk.Label(self.window, text="Parola").pack(pady=5)
        self.password = tk.Entry(self.window, show='*')
        self.password.pack(fill='x', padx=20)

        tk.Label(self.window, text="Confirmare parola").pack(pady=5)
        self.confirm_password = tk.Entry(self.window, show="*")
        self.confirm_password.pack(fill="x", padx=20)

        tk.Button(self.window, text="Inregistrare", command=self.register_user).pack(pady=20)

    def register_user(self):
        username = self.username.get().strip()
        password = self.password.get().strip()
        confirm_password = self.confirm_password.get().strip()

        if not username or not password:
            messagebox.showerror("Eroare", 'Completati toate campurile', parent=self.window)

            return

        if password != confirm_password:
            messagebox.showerror("Eroare", 'Parole diferite', parent=self.window)

            return

        try:
            success = register(username, password)
        except Exception as e:
            messagebox.showerror("Eroare", f'Nu ma pot conecta la baza de date:\n{e}', parent=self.window)

            return

        if success:
            messagebox.showinfo("Succes", 'Cont creat cu succes', parent=self.window)
            self.window.destroy()
        else:
            messagebox.showerror("Eroare", 'Utilizatorul exista', parent=self.window)