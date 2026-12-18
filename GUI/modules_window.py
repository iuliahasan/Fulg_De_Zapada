import tkinter as tk
from tkinter import messagebox, ttk
from tkinter import filedialog
from datetime import datetime
from fpdf import FPDF
from Database.database import get_connection
from pathlib import Path

TOPICS = ["python", "sql", "oracle", "retele", "algoritmi"]

class ModulesWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Module de Studiu")
        self.window.geometry("680x540")
        self.window.grab_set()

        top = tk.Frame(self.window)
        top.pack(fill='x', padx=10, pady=(10, 0))

        self.pdf_button = tk.Button(top, text='Export PDF', command=self.export_pdf)
        self.pdf_button.pack(side='right', padx=(0, 5))

        # --- BARA DE FILTRARE ---
        filter_frame = tk.Frame(self.window, padx=15, pady=10)
        filter_frame.pack(fill="x")

        tk.Label(filter_frame, text="Filtrează după topic:", font=("Arial", 10, "bold")).pack(side="left")
        self.filter_var = tk.StringVar(value="Toate")
        filter_options = ["Toate"] + TOPICS

        ttk.Combobox(
            filter_frame, textvariable=self.filter_var, values=filter_options, state="readonly", width=15
        ).pack(side="left", padx=8)
        self.filter_var.trace_add("write", lambda *_: self.load_modules())

        tk.Button(filter_frame, text="Șterge modulul selectat", fg="#c0392b", command=self.delete_selected).pack(side="right")

        # --- TABEL MODULE (Treeview) ---
        table_frame = tk.Frame(self.window, padx=15)
        table_frame.pack(fill="both", expand=True)

        columns = ("id", "topic", "title", "difficulty", "duration")

        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        self.tree.heading("id", text="ID")
        self.tree.heading("topic", text="Topic")
        self.tree.heading("title", text="Titlu Modul")
        self.tree.heading("difficulty", text="Dificultate (1-10)")
        self.tree.heading("duration", text="Durată (min)")

        self.tree.column("id", width=45, anchor="center")
        self.tree.column("topic", width=95, anchor="center")
        self.tree.column("title", width=310, anchor="w")
        self.tree.column("difficulty", width=105, anchor="center")
        self.tree.column("duration", width=95, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # --- FORMULAR ADAUGARE MODUL NOU ---
        add_frame = tk.LabelFrame(self.window, text=" Adaugă Modul Nou", font=("Arial", 10, "bold"), padx=15, pady=10)
        add_frame.pack(fill="x", padx=15, pady=15)

        # Randul 1: Topic + Titlu
        row1 = tk.Frame(add_frame)
        row1.pack(fill="x", pady=(0, 8))

        tk.Label(row1, text="Topic:").pack(side="left")
        self.topic_combo = ttk.Combobox(row1, values=TOPICS, width=14)
        self.topic_combo.set("python")
        self.topic_combo.pack(side="left", padx=(5, 15))

        tk.Label(row1, text="Titlu modul:").pack(side="left")
        self.title_entry = tk.Entry(row1)
        self.title_entry.pack(side="left", fill="x", expand=True, padx=(5, 0))

        # Randul 2: Dificultate + Durata + Buton Adauga
        row2 = tk.Frame(add_frame)
        row2.pack(fill="x")

        tk.Label(row2, text="Dificultate (1-10):").pack(side="left")
        self.diff_spin = tk.Spinbox(row2, from_=1, to=10, width=5)
        self.diff_spin.delete(0, tk.END)
        self.diff_spin.insert(0, "3")
        self.diff_spin.pack(side="left", padx=(5, 20))

        tk.Label(row2, text="Durată (minute):").pack(side="left")
        self.dur_spin = tk.Spinbox(row2, from_=5, to=180, increment=5, width=6)
        self.dur_spin.delete(0, tk.END)
        self.dur_spin.insert(0, "30")
        self.dur_spin.pack(side="left", padx=(5, 20))

        tk.Button(row2, text="Adaugă Modul", bg="#27ae60", fg="white", font=("Arial", 9, "bold"), command=self.add_module).pack(side="right")

        self.load_modules()

    def load_modules(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        selected_topic = self.filter_var.get()
        conn = get_connection()
        cursor = conn.cursor()

        try:
            if selected_topic == "Toate":
                cursor.execute(
                    "SELECT module_id, topic, title, difficulty, duration_minutes FROM Study_Modules ORDER BY topic, difficulty")
            else:
                cursor.execute(
                    "SELECT module_id, topic, title, difficulty, duration_minutes FROM Study_Modules WHERE LOWER(topic) = ? ORDER BY difficulty",
                    [selected_topic.lower()]
                )

            for row in cursor.fetchall():
                self.tree.insert("", tk.END, values=(row[0], row[1].upper(), row[2], f"{row[3]}/10", f"{row[4]} min"))

        finally:
            cursor.close()
            conn.close()

    def export_pdf(self):
        """Exporta modulele afisate in tabelul self.tree intr-un document PDF."""
        rows = [self.tree.item(item, "values") for item in self.tree.get_children()]
        if not rows:
            messagebox.showwarning("Atenție", "Nu există module în tabel de exportat!", parent=self.window)
            return

        selected_topic = self.filter_var.get()
        default_name = f"Programa_{selected_topic}_{datetime.now().strftime('%Y-%m-%d')}.pdf"
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("Fișiere PDF", "*.pdf")],
            initialfile=default_name,
            title="Salvează programa de studiu ca PDF",
            parent=self.window
        )

        if not file_path:
            return

        try:
            pdf = FPDF()
            pdf.add_page()
            pdf.set_auto_page_break(auto=True, margin=15)

            arial_path = Path("C:/Windows/Fonts/arial.ttf")
            arial_bold_path = Path("C:/Windows/Fonts/arialbd.ttf")
            use_unicode = arial_path.exists() and arial_bold_path.exists()

            if use_unicode:
                pdf.add_font("ArialUnicode", "", str(arial_path))
                pdf.add_font("ArialUnicode", "B", str(arial_bold_path))
                font_name = "ArialUnicode"
            else:
                font_name = "Helvetica"

            def fmt(text):
                if use_unicode:
                    return str(text)
                return str(text).translate(str.maketrans("ăâîșțĂÂÎȘȚ", "aaistAAIST"))

            # Titlu document
            pdf.set_font(font_name, "B", 16)
            pdf.cell(0, 10, fmt(f"Programă de Studiu - {selected_topic.upper()}"), ln=True, align="C")

            pdf.set_font(font_name, "", 10)
            data_str = datetime.now().strftime("%d.%m.%Y %H:%M")
            pdf.cell(0, 8, fmt(f"Total module: {len(rows)} | Generat la: {data_str}"), ln=True, align="C")
            pdf.ln(5)

            # Antet tabel
            pdf.set_font(font_name, "B", 10)
            pdf.set_fill_color(230, 236, 245)
            pdf.cell(15, 8, "ID", border=1, align="C", fill=True)
            pdf.cell(30, 8, "Topic", border=1, align="C", fill=True)
            pdf.cell(95, 8, fmt("Titlu Modul"), border=1, align="L", fill=True)
            pdf.cell(25, 8, "Dificultate", border=1, align="C", fill=True)
            pdf.cell(25, 8, fmt("Durată"), border=1, align="C", fill=True, ln=True)

            # Randurile din tabel
            pdf.set_font(font_name, "", 10)
            total_minutes = 0
            for r in rows:
                mod_id, topic, title, diff, dur = r
                mins = int(str(dur).replace(" min", "").strip())
                total_minutes += mins

                pdf.cell(15, 8, fmt(mod_id), border=1, align="C")
                pdf.cell(30, 8, fmt(topic), border=1, align="C")
                pdf.cell(95, 8, fmt(title[:48]), border=1, align="L")
                pdf.cell(25, 8, fmt(diff), border=1, align="C")
                pdf.cell(25, 8, fmt(dur), border=1, align="C", ln=True)

            pdf.ln(4)
            pdf.set_font(font_name, "B", 11)
            pdf.cell(0, 8, fmt(f"Durată totală estimată: {total_minutes} minute ({round(total_minutes / 60, 1)} ore)"), ln=True, align="R")

            pdf.output(file_path)
            messagebox.showinfo("Succes", f"Programa a fost salvată în PDF:\n{file_path}", parent=self.window)

        except Exception as e:
            messagebox.showerror("Eroare", f"Nu am putut genera PDF-ul:\n{e}", parent=self.window)

    def add_module(self):
        topic = self.topic_combo.get().strip().lower()
        title = self.title_entry.get().strip()

        if not topic or not title:
            messagebox.showerror("Eroare", "Completează topicul și titlul modulului!", parent=self.window)

            return

        try:
            difficulty = int(self.diff_spin.get())
            duration = int(self.dur_spin.get())

            if not (1 <= difficulty <= 10) or duration <= 0:
                raise ValueError

        except ValueError:
            messagebox.showerror("Eroare", "Dificultatea trebuie să fie între 1 și 10, iar durata > 0 minute!",
                                 parent=self.window)

            return

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO Study_Modules (topic, title, difficulty, duration_minutes) VALUES (?, ?, ?, ?)",
                [topic, title, difficulty, duration]
            )
            conn.commit()

            self.title_entry.delete(0, tk.END)
            self.load_modules()

            messagebox.showinfo("Succes", f"Modulul '{title}' a fost adăugat (disponibil și pe Web)!",
                                parent=self.window)
        finally:
            cursor.close()
            conn.close()

    def delete_selected(self):
        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning("Atenție", "Selectează un modul din tabel pentru a-l șterge!", parent=self.window)

            return

        item_values = self.tree.item(selected[0], "values")
        module_id, module_title = item_values[0], item_values[2]

        if not messagebox.askyesno("Confirmare", f"Sigur vrei să ștergi modulul:\n'{module_title}'?",
                                   parent=self.window):
            return

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("DELETE FROM Study_Modules WHERE module_id = ?", [module_id])
            conn.commit()
            self.load_modules()
        finally:
            cursor.close()
            conn.close()