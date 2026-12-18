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

        self.forgot_button = tk.Button(
            self.window,
            text='Schimbă / Resetează parola',
            fg='#2980b9',
            bd=0,
            cursor='hand2',
            command=self.open_reset_password
        )
        self.forgot_button.pack(pady=(0, 10))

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

    def open_reset_password(self):
        reset_win = tk.Toplevel(self.window)
        reset_win.title("Resetare / Schimbare Parolă")
        reset_win.geometry("350x260")
        reset_win.resizable(False, False)
        reset_win.grab_set()

        tk.Label(reset_win, text="Utilizator:").pack(anchor="w", padx=20, pady=(15, 2))
        user_entry = tk.Entry(reset_win)
        user_entry.pack(fill="x", padx=20)
        # Pre-completam username-ul daca era deja scris in fereastra de login
        user_entry.insert(0, self.username_entry.get().strip())

        tk.Label(reset_win, text="Parola nouă (minim 8 caractere):").pack(anchor="w", padx=20, pady=(10, 2))
        new_pwd_entry = tk.Entry(reset_win, show="*")
        new_pwd_entry.pack(fill="x", padx=20)

        tk.Label(reset_win, text="Confirmă parola nouă:").pack(anchor="w", padx=20, pady=(10, 2))
        confirm_pwd_entry = tk.Entry(reset_win, show="*")
        confirm_pwd_entry.pack(fill="x", padx=20)

        def save_new_password():
            from Database.database import get_connection
            from Services.authentication import hash_password

            u = user_entry.get().strip()
            p1 = new_pwd_entry.get().strip()
            p2 = confirm_pwd_entry.get().strip()

            if not u or not p1 or not p2:
                messagebox.showerror("Eroare", "Completează toate câmpurile!", parent=reset_win)
                return
            if len(p1) < 4:
                messagebox.showerror("Eroare", "Parola trebuie să aibă minim 4 caractere!", parent=reset_win)
                return
            if p1 != p2:
                messagebox.showerror("Eroare", "Parolele nu coincid!", parent=reset_win)
                return

            conn = get_connection()
            cursor = conn.cursor()
            try:
                cursor.execute("SELECT userId FROM Utilizatori WHERE username = ?", [u])
                if not cursor.fetchone():
                    messagebox.showerror("Eroare", "Utilizatorul nu există!", parent=reset_win)
                    return

                cursor.execute(
                    "UPDATE Utilizatori SET password = ? WHERE username = ?",
                    [hash_password(p1), u]
                )
                conn.commit()
                messagebox.showinfo("Succes", "Parola a fost schimbată (valabilă și pe Web)!", parent=reset_win)
                reset_win.destroy()
            finally:
                cursor.close()
                conn.close()

        tk.Button(reset_win, text="Salvează Parola", command=save_new_password).pack(pady=18)

    def run(self):
        """Porneste fereastra; intoarce utilizatorul autentificat sau None."""
        self.window.mainloop()
        return self.user