import tkinter as tk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText
from Services.chatbot_service import process_question, get_user_history
from Database.database import get_connection
from GUI.statistics_window import StatisticsWindow
from GUI.modules_window import ModulesWindow
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

LEVELS = ['beginner', 'intermediate', 'advanced']

class ChatbotWindow:
    def __init__(self, user):
        self.user = user

        self.window = tk.Tk()
        self.window.title(f'Fulg de Zapada - {user.username}')
        self.window.geometry('600x550')

        top = tk.Frame(self.window)
        top.pack(fill='x', padx=10, pady=(10, 0))
        tk.Label(top, text='Nivel:').pack(side='left')

        initial_level = user.current_level if user.current_level in LEVELS else 'beginner'
        self.level = tk.StringVar(value=initial_level)
        tk.OptionMenu(top, self.level, *LEVELS, command=self.on_level_change).pack(side='left', padx=5)

        self.web_button = tk.Button(top, text='Deschide interfata Web', command=self.open_web_version)
        self.web_button.pack(side='right')

        self.profile_button = tk.Button(top, text='Profil', command=self.open_profile)
        self.profile_button.pack(side='right', padx=(0, 5))

        self.modules_button = tk.Button(top, text='Module', command=self.open_modules)
        self.modules_button.pack(side='right', padx=(0, 5))

        self.chat_area = ScrolledText(self.window, wrap=tk.WORD, state='disabled')
        self.chat_area.pack(padx=10, pady=10, fill='both', expand=True)

        tk.Label(self.window, text='Introduceti intrebarea: ').pack(anchor='w', padx=10)

        bottom = tk.Frame(self.window)
        bottom.pack(fill='x', padx=10, pady=(0, 10))
        self.entry = tk.Entry(bottom)
        self.entry.pack(side='left', fill='x', expand=True)
        self.entry.bind('<Return>', self.send_question)

        self.send_button = tk.Button(bottom, text='Trimite', command=self.send_question)
        self.send_button.pack(side='left', padx=(10, 0))

        self.load_history()
        self.entry.focus()

    def _write(self, text):
        self.chat_area.configure(state='normal')
        self.chat_area.insert(tk.END, text)
        self.chat_area.configure(state='disabled')
        self.chat_area.see(tk.END)

    def _show_exchange(self, question, answer):
        self._write(f'Tu: {question}\n')
        self._write(f'Fulg:\n{answer}\n\n')

    def load_history(self):
        try:
            for conversation in get_user_history(self.user.username):
                self._show_exchange(conversation.question, conversation.answer)

        except Exception as e:
            self._write(f'(Istoricul nu a putut fi incarcat: {e})\n\n')

    def send_question(self, event=None):
        question = self.entry.get().strip()

        if not question:
            return

        try:
            answer = process_question(self.user.username, question, self.level.get())
        except Exception as e:
            messagebox.showerror('Eroare', f'Nu am putut genera raspunsul:\n{e}')
            return

        self._show_exchange(question, answer)
        self.entry.delete(0, tk.END)

    def on_level_change(self, new_level):
        """Salvează imediat în SQLite noul nivel selectat manual de utilizator."""

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "UPDATE student.Utilizatori SET current_level = :1 WHERE username = :2",
                [new_level, self.user.username]
            )

            conn.commit()
            self.user.level = new_level
        finally:
            cursor.close()
            conn.close()

    def open_web_version(self):
        """Porneste serverul web in fundal (daca nu ruleaza) si deschide browserul."""
        port = 8775
        url = f"http://localhost:{port}"

        # Verificam daca serverul web ruleaza deja pe portul 8775
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            server_running = (s.connect_ex(("127.0.0.1", port)) == 0)

        if not server_running:
            server_path = Path(__file__).resolve().parent.parent / "Web" / "server.py"

            if not server_path.exists():
                messagebox.showerror("Eroare", f"Nu am gasit serverul web la:\n{server_path}")
                return

            # Pornim serverul web in fundal folosind acelasi interpretor Python
            subprocess.Popen(
                [sys.executable, str(server_path)],
                cwd=str(server_path.parent)
            )
            time.sleep(0.8)  # Asteptam scurt ca serverul sa porneasca

        webbrowser.open(url)

    def open_profile(self):
        StatisticsWindow(self.window, self.user)

    def open_modules(self):
        ModulesWindow(self.window)

    def run(self):
        self.window.mainloop()