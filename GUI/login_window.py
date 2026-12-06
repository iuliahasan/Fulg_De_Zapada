import tkinter as tk
from tkinter import messagebox
from GUI.register_window import RegisterWindow
from Services.authentication import authenticate

class LoginWindow:
    def __init__(self):
        self.user = None

        self.window = tk.Tk()
        self.window.title('Fulg de Zapada - Autentificare')
        self.window.geometry('500x500')

        tk.Label(self.window, text='Utilizator: ').pack(pady=(20, 5))

        self.username_entry = tk.Entry(self.window)
        self.username_entry.pack(fill='x', padx=20)
        tk.Label(self.window, text='Parola: ').pack(pady=(20, 5))

        self.password_entry = tk.Entry(self.window, show='*')
        self.password_entry.pack(fill='x', padx=20)
        self.password_entry.bind('<Return>', lambda e: self.login())

        self.login_button = tk.Button(self.window, text='Login', command=self.login)
        self.login_button.pack(pady=20)

        self.register_button = tk.Button(self.window, text='Register', command=self.register)
        self.register_button.pack(pady=(0, 20))

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showerror('Eroare', 'Completati campurile de logare!')
            return

        try:
            user = authenticate(username, password)
        except Exception as e:
            messagebox.showerror('Eroare', f'Nu ma pot conecta la baza de date:\n{e}')
            return

        if user is None:
            messagebox.showerror('Eroare', 'Utilizator sau parola incorecta!')
            return

        self.user = user
        self.window.destroy()

    def register(self):
        RegisterWindow(self.window)

    def run(self):
        """Porneste fereastra; intoarce utilizatorul autentificat sau None."""
        self.window.mainloop()
        return self.user