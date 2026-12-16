import hashlib
import json
import os
import random
import re
import secrets
import sqlite3
import sys
from datetime import date, timedelta
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PARENT_ROOT = ROOT.parent

if str(PARENT_ROOT) not in sys.path:
    sys.path.append(str(PARENT_ROOT))

import code_zone
import knowledge

STATIC = ROOT / "static"
DB_PATH = ROOT / "fulg.db"
PORT = int(os.environ.get("PORT", 8775))

TOPICS = ["python", "sql", "oracle", "retele", "algoritmi"]
TARGET_DIFFICULTY = {"beginner": 5, "intermediate": 10, "advanced": 15}
XP = {"research": 10, "plan": 10, "run": 5, "quiz": 15}

SEED_MODULES = [
    ("python", "Variabile si tipuri de date", 1, 20),
    ("python", "Structuri de control", 2, 25),
    ("python", "Functii si scope", 3, 30),
    ("python", "Liste, dictionare, seturi", 3, 30),
    ("python", "Programare orientata pe obiecte", 5, 45),
    ("python", "Generatoare si decoratori", 7, 40),
    ("python", "Asyncio in practica", 8, 50),
    ("sql", "SELECT si filtrare", 1, 20),
    ("sql", "JOIN-uri explicate", 3, 30),
    ("sql", "GROUP BY si agregari", 3, 25),
    ("sql", "Subinterogari", 5, 35),
    ("sql", "Functii fereastra", 7, 40),
    ("sql", "Indexare si performanta", 8, 45),
    ("oracle", "Arhitectura Oracle DB", 4, 35),
    ("oracle", "PL/SQL: blocuri si cursoare", 5, 40),
    ("oracle", "Proceduri si triggere", 6, 40),
    ("oracle", "Tuning si planuri de executie", 9, 55),
    ("retele", "Modelul OSI", 2, 25),
    ("retele", "TCP vs UDP", 3, 25),
    ("retele", "Adresare IP si subnetare", 5, 35),
    ("retele", "Rutare dinamica", 7, 45),
    ("retele", "Securitatea retelelor", 8, 50),
    ("algoritmi", "Complexitate si notatia O", 2, 25),
    ("algoritmi", "Sortari clasice", 3, 30),
    ("algoritmi", "Cautare binara", 2, 20),
    ("algoritmi", "Grafuri: BFS si DFS", 5, 40),
    ("algoritmi", "Programare dinamica", 8, 50),
    ("algoritmi", "Algoritmi genetici", 7, 45),
]


# ---------------------------------------------------------------- database ---

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS Utilizatori (
                userId INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                current_level TEXT DEFAULT 'beginner',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                xp INTEGER DEFAULT 0,
                streak INTEGER DEFAULT 0,
                last_active TEXT
            );
            CREATE TABLE IF NOT EXISTS Discutii (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                title TEXT NOT NULL DEFAULT 'Conversație nouă',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS Conversatii (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                discutie_id INTEGER REFERENCES Discutii(id) ON DELETE CASCADE,
                username TEXT NOT NULL,
                mode TEXT NOT NULL DEFAULT 'research',
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                payload TEXT,
                rating INTEGER,
                quiz_done INTEGER DEFAULT 0,
                time TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS Study_Modules (
                module_id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT, title TEXT, difficulty INTEGER, duration_minutes INTEGER
            );
            """
        )
        if conn.execute("SELECT COUNT(*) FROM Study_Modules").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO Study_Modules(topic, title, difficulty, duration_minutes) VALUES (?,?,?,?)",
                SEED_MODULES,
            )


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def fetch_modules(question):
    """Logica de cautare in 3 pasi adusa din aplicatia desktop (geneticAlg.py)."""
    parts = [w.strip("?,.!;:") for w in knowledge.norm(question).split() if w.strip("?,.!;:")]

    with db() as conn:
        if not parts:
            return [dict(r) for r in conn.execute("SELECT * FROM Study_Modules").fetchall()]

        # Identificam topicul principal si cuvantul cheie
        topic = next((w for w in TOPICS if w in parts), parts[0])
        other_words = [w for w in parts if w != topic]
        keyword = other_words[0] if other_words else ""
        rows = []

        # 1. Cautare exacta: TOPIC + RADACINA CUVANT CHEIE in titlu (din desktop)
        if keyword:
            kw_root = keyword[:5] if len(keyword) >= 6 else keyword
            rows = conn.execute(
                "SELECT * FROM Study_Modules WHERE LOWER(topic) LIKE ? AND LOWER(title) LIKE ?",
                (f"%{topic}%", f"%{kw_root}%"),
            ).fetchall()
            # 2. Daca nu s-a gasit cuvantul in titlu, aducem toate modulele din acel TOPIC
            if not rows:
                rows = conn.execute(
                    "SELECT * FROM Study_Modules WHERE LOWER(topic) LIKE ?",
                    (f"%{topic}%",),
                ).fetchall()

            # 3. Cautare dupa orice cuvant din intrebare (folosind radacina de 5 caractere)
            if not rows:
                search_words = [w[:5] if len(w) >= 6 else w for w in parts]
                conditions = " OR ".join(["LOWER(title) LIKE ?" for _ in search_words])
                params = [f"%{w}%" for w in search_words]
                rows = conn.execute(f"SELECT * FROM Study_Modules WHERE {conditions}", params).fetchall()

            # 4. Fallback: daca nu se potriveste nimic, aducem toate modulele disponibile
            if not rows:
                rows = conn.execute("SELECT * FROM Study_Modules").fetchall()

        return [dict(r) for r in rows]

def me(conn, username):
    r = conn.execute(
        "SELECT username, current_level, created_at, xp, streak, last_active FROM Utilizatori WHERE username=?",
        (username,),
    ).fetchone()
    out = dict(r)
    out["languages"] = code_zone.available_languages()  # Reparat din codeZone in code_zone
    return out

def award(conn, username, points):
    """Adauga XP si actualizeaza seria de zile consecutive de invatare."""
    r = conn.execute("SELECT streak, last_active FROM Utilizatori WHERE username=?", (username,)).fetchone()
    today = date.today().isoformat()
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    streak = r["streak"] or 0
    if r["last_active"] != today:
        streak = streak + 1 if r["last_active"] == yesterday else 1
    conn.execute("UPDATE Utilizatori SET xp = xp + ?, streak = ?, last_active = ? WHERE username=?",
                 (points, streak, today, username))

def generate_optimal_study(question, level="beginner", max_time=90,
                           population_size=20, generations=15):
    topic = next((w for w in TOPICS if w in knowledge.norm(question)), "")
    modules = fetch_modules(question)  # <-- Foloseste cautarea avansata din desktop!
    n = len(modules)
    target = TARGET_DIFFICULTY.get(level.lower(), 9)

    def fitness(chrom):
        t = d = c = 0
        for i, g in enumerate(chrom):
            if g:
                t += modules[i]["duration_minutes"]
                d += modules[i]["difficulty"]
                c += 1
        if c == 0 or t > max_time:
            return 0
        return max(1, 100 - abs(target - d) * 5)

    population = [[random.randint(0, 1) for _ in range(n)] for _ in range(population_size)]
    history = []

    for gen in range(generations):
        population.sort(key=fitness, reverse=True)
        scores = [fitness(c) for c in population]
        history.append({"generation": gen, "best": scores[0], "avg": round(sum(scores) / len(scores), 2),
                        "worst": scores[-1], "population": [c[:] for c in population]})
        parents = population[: population_size // 2]
        nxt = [p[:] for p in parents]
        while len(nxt) < population_size:
            p1, p2 = random.sample(parents, 2)
            if n > 1:
                cut = random.randint(1, n - 1)
                child = p1[:cut] + p2[cut:]
            else:
                child = p1[:]
            if random.random() < 0.1:
                k = random.randint(0, n - 1)
                child[k] = 1 - child[k]
            nxt.append(child)
        population = nxt

    best = max(population, key=fitness)
    best_fit = fitness(best)
    scores = [fitness(c) for c in population]
    history.append({"generation": generations, "best": max(scores), "avg": round(sum(scores) / len(scores), 2),
                    "worst": min(scores), "population": sorted([c[:] for c in population], key=fitness, reverse=True)})

    selected = [modules[i] for i, g in enumerate(best) if g]
    total_time = sum(m["duration_minutes"] for m in selected)
    total_diff = sum(m["difficulty"] for m in selected)

    if not selected or best_fit == 0:
        text = "Nu am putut genera un plan optimizat pentru parametrii ceruti."
    else:
        lines = [f"Plan de studiu optimizat (Nivel: {level}, durata: {total_time}/{max_time} minute)"]
        for i, m in enumerate(selected, 1):
            lines.append(f"{i}. {m['topic'].upper()} - {m['title']} ({m['difficulty']}/10, {m['duration_minutes']} minute)")
        text = "\n".join(lines)

    return {
        "kind": "plan", "topic": topic or "general", "level": level, "max_time": max_time, "target_difficulty": target,
        "modules": modules, "selected": selected, "total_time": total_time, "total_difficulty": total_diff,
        "fitness": best_fit, "chromosome": best, "history": history, "text": text,
        "params": {"population": population_size, "generations": generations, "mutation": 0.1},
    }

# --------------------------------------------------------------- http api ---

SESSIONS = {}  # token -> username
THREAD_RE = re.compile(r"^/api/threads/(\d+)$")


def message_row(r):
    return {"id": r["id"], "mode": r["mode"], "question": r["question"], "answer": r["answer"], "time": r["time"],
            "rating": r["rating"], "quiz_done": bool(r["quiz_done"]),
            "payload": json.loads(r["payload"]) if r["payload"] else None}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(STATIC), **kw)

    def log_message(self, fmt, *args):
        print("[fulg]", fmt % args)

    def end_headers(self):
        if not self.path.startswith("/api/"):
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def _json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        length = int(self.headers.get("Content-Length") or 0)
        if not length:
            return {}
        try:
            return json.loads(self.rfile.read(length))
        except json.JSONDecodeError:
            return {}

    def _token(self):
        return self.headers.get("Authorization", "").removeprefix("Bearer ").strip()

    def _user(self):
        return SESSIONS.get(self._token())

    def _owned_thread(self, conn, user, tid):
        return conn.execute("SELECT * FROM Discutii WHERE id=? AND username=?", (tid, user)).fetchone()

    # ------------------------------------------------------------- GET ---
    def do_GET(self):
        if not self.path.startswith("/api/"):
            return super().do_GET()
        user = self._user()
        if self.path == "/api/modules":
            with db() as conn:
                return self._json(200, [dict(r) for r in conn.execute("SELECT * FROM Study_Modules")])
        if self.path == "/api/concepts":
            return self._json(200, [{"id": c["id"], "title": c["title"], "area": c["area"]} for c in knowledge.CONCEPTS])
        if not user:
            return self._json(401, {"error": "Neautentificat"})
        with db() as conn:
            if self.path == "/api/me":
                return self._json(200, me(conn, user))
            if self.path == "/api/threads":
                rows = conn.execute(
                    """SELECT d.id, d.title, d.updated_at, COUNT(c.id) AS count,
                              (SELECT mode FROM Conversatii WHERE discutie_id=d.id ORDER BY id DESC LIMIT 1) AS mode
                       FROM Discutii d LEFT JOIN Conversatii c ON c.discutie_id = d.id
                       WHERE d.username=? GROUP BY d.id ORDER BY d.updated_at DESC, d.id DESC""", (user,)).fetchall()
                return self._json(200, [dict(r) for r in rows])
            m = THREAD_RE.match(self.path)
            if m:
                t = self._owned_thread(conn, user, int(m.group(1)))
                if not t:
                    return self._json(404, {"error": "Conversația nu există"})
                rows = conn.execute("SELECT * FROM Conversatii WHERE discutie_id=? ORDER BY id", (t["id"],)).fetchall()
                return self._json(200, {"thread": dict(t), "messages": [message_row(r) for r in rows]})
        return self._json(404, {"error": "Not found"})

    # ---------------------------------------------------------- DELETE ---
    def do_DELETE(self):
        user = self._user()
        m = THREAD_RE.match(self.path)
        if not user:
            return self._json(401, {"error": "Neautentificat"})
        if not m:
            return self._json(404, {"error": "Not found"})
        with db() as conn:
            if not self._owned_thread(conn, user, int(m.group(1))):
                return self._json(404, {"error": "Conversația nu există"})
            conn.execute("DELETE FROM Conversatii WHERE discutie_id=?", (int(m.group(1)),))
            conn.execute("DELETE FROM Discutii WHERE id=?", (int(m.group(1)),))
        return self._json(200, {"ok": True})

    # ------------------------------------------------------------ POST ---
    def do_POST(self):
        data = self._body()

        if self.path in ("/api/register", "/api/login"):
            u, p = (data.get("username") or "").strip(), (data.get("password") or "").strip()
            if not u or not p:
                return self._json(400, {"error": "Completați toate câmpurile"})
            if self.path == "/api/register":
                if len(p) < 4:
                    return self._json(400, {"error": "Parola trebuie să aibă minim 4 caractere"})
                try:
                    with db() as conn:
                        conn.execute("INSERT INTO Utilizatori(username, password, current_level) VALUES (?,?,?)",
                                     (u, hash_password(p), data.get("level") or "beginner"))
                except sqlite3.IntegrityError:
                    return self._json(409, {"error": "Utilizatorul există deja"})
            else:
                with db() as conn:
                    r = conn.execute("SELECT password FROM Utilizatori WHERE username=?", (u,)).fetchone()
                if not r or r["password"] != hash_password(p):
                    return self._json(401, {"error": "Utilizator sau parolă incorectă"})
            token = secrets.token_urlsafe(24)
            SESSIONS[token] = u
            return self._json(200, {"token": token, "username": u})

        if self.path == "/api/logout":
            SESSIONS.pop(self._token(), None)
            return self._json(200, {"ok": True})

        user = self._user()
        if not user:
            return self._json(401, {"error": "Neautentificat"})
        level = data.get("level") if data.get("level") in TARGET_DIFFICULTY else "beginner"

        if self.path == "/api/threads":
            with db() as conn:
                cur = conn.execute("INSERT INTO Discutii(username) VALUES (?)", (user,))
                return self._json(200, dict(conn.execute("SELECT * FROM Discutii WHERE id=?", (cur.lastrowid,)).fetchone()))

        if self.path == "/api/ask":
            question = (data.get("question") or "").strip()
            code = (data.get("code") or "").strip()
            lang = data.get("language") if data.get("language") in code_zone.LANGS else "python"
            mode = "plan" if data.get("mode") == "plan" else "research"
            if not question and not code:
                return self._json(400, {"error": "Întrebarea este goală"})
            if not question:
                question = "Poți să-mi verifici codul?"

            if mode == "plan":
                max_time = max(15, min(300, int(data.get("max_time") or 90)))
                generations = max(5, min(80, int(data.get("generations") or 15)))
                result = generate_optimal_study(question, level, max_time, generations=generations)
                text = result["text"]
            else:
                result = knowledge.answer(question, level)
                if code:
                    result["verification"] = {"language": lang, "code": code, **code_zone.analyze(lang, code, level)}
                    if result["kind"] in ("unknown", "greeting"):
                        result["kind"] = "verification"
                        result["text"] = "Am verificat codul tău. Iată ce am observat:"
                result["level"] = level
                text = knowledge.plain_text(result) or result.get("verification", {}).get("summary", "")

            with db() as conn:
                tid = data.get("thread_id")
                thread = self._owned_thread(conn, user, int(tid)) if tid else None
                title = question if len(question) <= 48 else question[:46].rstrip() + "…"
                if not thread:
                    tid = conn.execute("INSERT INTO Discutii(username, title) VALUES (?, ?)", (user, title)).lastrowid
                else:
                    tid = thread["id"]
                    if conn.execute("SELECT COUNT(*) FROM Conversatii WHERE discutie_id=?", (tid,)).fetchone()[0] == 0:
                        conn.execute("UPDATE Discutii SET title=? WHERE id=?", (title, tid))
                conn.execute("UPDATE Discutii SET updated_at=CURRENT_TIMESTAMP WHERE id=?", (tid,))
                cur = conn.execute(
                    "INSERT INTO Conversatii(discutie_id, username, mode, question, answer, payload) VALUES (?,?,?,?,?,?)",
                    (tid, user, mode, question, text, json.dumps(result, ensure_ascii=False)))
                conn.execute("UPDATE Utilizatori SET current_level=? WHERE username=?", (level, user))
                award(conn, user, XP[mode])
                row = conn.execute("SELECT * FROM Conversatii WHERE id=?", (cur.lastrowid,)).fetchone()
                return self._json(200, {"thread_id": tid, "message": message_row(row), "me": me(conn, user), "xp_gained": XP[mode]})

        if self.path == "/api/run":
            lang = data.get("language")
            if lang not in code_zone.LANGS:
                return self._json(400, {"error": "Limbaj necunoscut"})
            result = code_zone.run(lang, data.get("code") or "", data.get("stdin") or "")
            with db() as conn:
                award(conn, user, XP["run"])
                return self._json(200, {"result": result, "me": me(conn, user), "xp_gained": XP["run"]})

        if self.path == "/api/analyze":
            lang = data.get("language")
            if lang not in code_zone.LANGS:
                return self._json(400, {"error": "Limbaj necunoscut"})
            return self._json(200, code_zone.analyze(lang, data.get("code") or "", level))

        if self.path in ("/api/rate", "/api/quiz"):
            mid = int(data.get("message_id") or 0)
            with db() as conn:
                r = conn.execute("SELECT * FROM Conversatii WHERE id=? AND username=?", (mid, user)).fetchone()
                if not r:
                    return self._json(404, {"error": "Mesajul nu există"})
                gained = 0
                if self.path == "/api/rate":
                    rating = 1 if data.get("rating") == 1 else -1
                    conn.execute("UPDATE Conversatii SET rating=? WHERE id=?", (rating, mid))
                elif not r["quiz_done"]:
                    conn.execute("UPDATE Conversatii SET quiz_done=1 WHERE id=?", (mid,))
                    if data.get("correct"):
                        gained = XP["quiz"]
                        award(conn, user, gained)
                return self._json(200, {"ok": True, "me": me(conn, user), "xp_gained": gained})

        return self._json(404, {"error": "Not found"})

if __name__ == "__main__":
    init_db()
    print(f"❄  Fulg de Zapada ruleaza pe http://localhost:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()