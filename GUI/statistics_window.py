import tkinter as tk
from tkinter import ttk
from Database.database import get_connection

class StatisticsWindow:
    def __init__(self, parent, user):
        self.user = user

        self.window = tk.Toplevel(parent)
        self.window.title(f"Profil & Statistici - {user.username}")
        self.window.geometry("450x450")
        self.window.resizable(False, False)
        self.window.grab_set()  # Focalizeaza fereastra curenta

        self.stats = self._fetch_stats()

        # --- Antet Profil ---
        header = tk.Frame(self.window, bg="#2c3e50", pady=15)
        header.pack(fill="x")

        tk.Label(
            header, text=f"👤 {self.user.username}",
            font=("Arial", 16, "bold"), bg="#2c3e50", fg="white"
        ).pack()

        created = str(self.stats["created_at"] or "Necunoscut")[:10]

        tk.Label(
            header, text=f"Membru din: {created} | Nivel: {self.user.current_level.capitalize()}",
            font=("Arial", 9), bg="#2c3e50", fg="#bdc3c7"
        ).pack(pady=(3, 0))

        # --- SECTIUNE STATISTICI ---
        stats_frame = tk.LabelFrame(self.window, text=" Progres & Activitate ", font=("Arial", 10, "bold"), padx=15,
                                    pady=10)
        stats_frame.pack(fill="x", padx=15, pady=15)

        xp = self.stats["xp"]
        streak = self.stats["streak"]
        total_msgs = self.stats["total_messages"]
        total_threads = self.stats["total_threads"]

        # Calcul rang si progres XP (100 XP per rang)
        rank_level = (xp // 100) + 1
        xp_in_rank = xp % 100

        grid = tk.Frame(stats_frame)
        grid.pack(fill="x")

        self._stat_box(grid, "⭐ Total XP", f"{xp} XP (Rang {rank_level})", 0, 0)
        self._stat_box(grid, "🔥 Streak", f"{streak} zile consecutive", 0, 1)
        self._stat_box(grid, "💬 Mesaje trimise", str(total_msgs), 1, 0)
        self._stat_box(grid, "📂 Conversații", str(total_threads), 1, 1)

        # Bara de progres catre urmatorul rang
        tk.Label(stats_frame, text=f"Progres către Rangul {rank_level + 1}: {xp_in_rank}/100 XP",
                 font=("Arial", 9)).pack(anchor="w", pady=(10, 2))
        progress = ttk.Progressbar(stats_frame, orient="horizontal", length=380, mode="determinate", value=xp_in_rank)
        progress.pack(fill="x")

        tk.Button(self.window, text="Închide", width=15, command=self.window.destroy).pack(pady=5)

    def _stat_box(self, parent, title, value, row, col):
        box = tk.Frame(parent, bd=1, relief="solid", padx=10, pady=8)
        box.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")

        parent.columnconfigure(col, weight=1)

        tk.Label(box, text=title, font=("Arial", 9), fg="#555").pack(anchor="w")
        tk.Label(box, text=value, font=("Arial", 11, "bold")).pack(anchor="w", pady=(2, 0))

    def _fetch_stats(self):
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "SELECT xp, streak, created_at FROM Utilizatori WHERE username = ?",
                [self.user.username]
            )
            u_row = cursor.fetchone()

            cursor.execute(
                "SELECT COUNT(*) FROM Conversatii WHERE username = ?",
                [self.user.username]
            )
            total_msgs = cursor.fetchone()[0]
            cursor.execute(
                "SELECT COUNT(*) FROM Discutii WHERE username = ?",
                [self.user.username]
            )
            total_threads = cursor.fetchone()[0]

            return {
                "xp": (u_row[0] or 0) if u_row else 0,
                "streak": (u_row[1] or 0) if u_row else 0,
                "created_at": u_row[2] if u_row else None,
                "total_messages": total_msgs,
                "total_threads": total_threads,
            }

        finally:
            cursor.close()
            conn.close()