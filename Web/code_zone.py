"""
Zona de cod din Fulg de Zapada: rulare (ca un compilator online) si asistentul de cod.

Asistentul citeste codul si cerintele scrise in comentarii si ofera sugestii de corectare, imbunatatire si
completare — indicii si schelete, nu solutii complete (regula pedagogica din documentatie).

Codul ruleaza local, pe masina care porneste serverul (serverul asculta doar pe 127.0.0.1),
cu limita de timp si de output.
"""

import ast
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

from knowledge import norm

LANGS = {"python": ".py", "c": ".c", "cpp": ".cpp"}
RUN_TIMEOUT = 5
COMPILE_TIMEOUT = 20
MAX_OUTPUT = 20000


def _cut(text):
    return text if len(text) <= MAX_OUTPUT else text[:MAX_OUTPUT] + "\n… (output trunchiat)"


def _compiler(lang):
    names = ["cc", "gcc", "clang"] if lang == "c" else ["c++", "g++", "clang++"]
    return next((shutil.which(n) for n in names if shutil.which(n)), None)


_SYSROOT = {}


def _extra_flags(lang):
    """Pe macOS, Command Line Tools pot avea un SDK implicit mai nou decat compilatorul.
    Gasim o singura data un SDK compatibil (compiland un program minimal) si il refolosim."""
    if sys.platform != "darwin":
        return []
    if lang in _SYSROOT:
        return _SYSROOT[lang]
    cc = _compiler(lang)
    probe = "#include <iostream>\nint main(){std::cout<<1;}" if lang == "cpp" else "#include <stdio.h>\nint main(){puts(\"1\");}"
    sdk_dir = "/Library/Developer/CommandLineTools/SDKs"
    candidates = [[]]
    if os.path.isdir(sdk_dir):
        candidates += [["-isysroot", os.path.join(sdk_dir, d)] for d in sorted(os.listdir(sdk_dir), reverse=True) if d[6:7].isdigit()]
    with tempfile.TemporaryDirectory(prefix="fulg_") as tmp:
        src = os.path.join(tmp, "probe" + LANGS[lang])
        with open(src, "w") as f:
            f.write(probe)
        for flags in candidates:
            try:
                ok = subprocess.run([cc, *flags, src, "-o", os.path.join(tmp, "p")], capture_output=True, timeout=COMPILE_TIMEOUT).returncode == 0
            except subprocess.TimeoutExpired:
                ok = False
            if ok:
                _SYSROOT[lang] = flags
                return flags
    _SYSROOT[lang] = []
    return []


def available_languages():
    return {"python": True, "c": bool(_compiler("c")), "cpp": bool(_compiler("cpp"))}


# ------------------------------------------------------------------- run ---

def run(lang, code, stdin=""):
    if lang not in LANGS:
        return {"ok": False, "stderr": f"Limbaj necunoscut: {lang}", "stdout": "", "exit_code": -1, "time_ms": 0}
    with tempfile.TemporaryDirectory(prefix="fulg_") as tmp:
        src = os.path.join(tmp, "main" + LANGS[lang])
        with open(src, "w", encoding="utf-8") as f:
            f.write(code)

        compile_output = ""
        if lang == "python":
            cmd = [sys.executable, "-I", src]
        else:
            cc = _compiler(lang)
            if not cc:
                return {"ok": False, "stdout": "", "stderr": "Nu există un compilator C/C++ instalat pe server.",
                        "exit_code": -1, "time_ms": 0}
            exe = os.path.join(tmp, "prog")
            std = "-std=c11" if lang == "c" else "-std=c++17"
            try:
                comp = subprocess.run([cc, *_extra_flags(lang), std, "-Wall", "-O1", src, "-o", exe, "-lm"],
                                      capture_output=True, text=True, timeout=COMPILE_TIMEOUT, cwd=tmp)
            except subprocess.TimeoutExpired:
                return {"ok": False, "stdout": "", "stderr": "Compilarea a depășit limita de timp.", "exit_code": -1, "time_ms": 0}
            compile_output = comp.stderr.replace(src, "main" + LANGS[lang])
            if comp.returncode != 0:
                return {"ok": False, "stdout": "", "stderr": "", "compile_output": _cut(compile_output),
                        "exit_code": comp.returncode, "time_ms": 0, "stage": "compile"}
            cmd = [exe]

        t0 = time.perf_counter()
        try:
            proc = subprocess.run(cmd, input=stdin, capture_output=True, text=True, timeout=RUN_TIMEOUT, cwd=tmp,
                                  env={"PATH": os.environ.get("PATH", ""), "PYTHONIOENCODING": "utf-8", "LANG": "C.UTF-8"})
        except subprocess.TimeoutExpired as e:
            out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
            return {"ok": False, "stdout": _cut(out), "stderr": f"Programul a depășit limita de {RUN_TIMEOUT} secunde (buclă infinită sau așteaptă input?).",
                    "exit_code": -1, "time_ms": RUN_TIMEOUT * 1000, "compile_output": compile_output}
        ms = round((time.perf_counter() - t0) * 1000)
        return {"ok": proc.returncode == 0, "stdout": _cut(proc.stdout), "stderr": _cut(proc.stderr.replace(src, "main" + LANGS[lang])),
                "exit_code": proc.returncode, "time_ms": ms, "compile_output": _cut(compile_output)}


# ---------------------------------------------------- requirement hints ---

REQUIREMENT_MARKERS = ["todo", "fixme", "cerinta", "cerinte", "task", "implement", "scrie", "calculeaz", "sorteaz",
                       "cauta", "citest", "citeste", "afiseaz", "afiseaza", "verific", "returneaz", "gaseste",
                       "numara", "construieste", "creeaza", "determina", "?"]

HINT_RULES = [
    (["sort", "ordon", "crescator", "descrescator"], "sortare", [
        "Ce algoritm vrei să exersezi? Bubble/insertion (O(n²)) sunt bune pentru învățare, merge sort pentru eficiență.",
        "Dacă scopul nu e algoritmul în sine, verifică funcțiile din bibliotecă (sorted / std::sort) și parametrul de cheie.",
        "Testează pe o listă goală, cu un element și cu elemente egale."]),
    (["cauta", "caut", "gaseste", "exista", "binar"], "cautare", [
        "Datele sunt sortate? Dacă da, căutarea binară înjumătățește spațiul la fiecare pas (O(log n)).",
        "Ce returnezi când elementul nu există? Decide asta înainte să scrii bucla.",
        "Pentru multe căutări repetate, o mulțime/dicționar dă O(1) în medie."]),
    (["prim", "prime"], "numere prime", [
        "Un număr n > 1 e prim dacă nu are divizori între 2 și √n — nu e nevoie să mergi până la n.",
        "Tratează separat cazurile 0, 1 și 2.",
        "Pentru multe numere, gândește-te la Ciurul lui Eratostene."]),
    (["factorial"], "factorial", [
        "Care e cazul de bază? (0! = 1)",
        "Poți scrie varianta iterativă și pe cea recursivă — compară-le.",
        "Atenție la depășire în C/C++: factorialul crește foarte repede (folosește long long)."]),
    (["fibonacci"], "Fibonacci", [
        "Varianta recursivă naivă e O(2ⁿ) — de ce? Desenează arborele de apeluri pentru n = 5.",
        "Poți memora rezultatele (memoizare) sau poți păstra doar ultimele două valori într-o buclă."]),
    (["palindrom"], "palindrom", [
        "Compară primul caracter cu ultimul, al doilea cu penultimul… când te poți opri?",
        "Decide ce faci cu spațiile și literele mari/mici."]),
    (["maxim", "minim", "cel mai mare", "cel mai mic"], "maxim/minim", [
        "Cu ce valoare inițializezi rezultatul? Primul element e de obicei cea mai sigură alegere.",
        "Ce se întâmplă dacă lista e goală?"]),
    (["suma", "medie", "media", "total"], "sumă/medie", [
        "Folosește un acumulator inițializat cu 0 înainte de buclă.",
        "La medie: atenție la împărțirea la zero și la împărțirea întreagă în C/C++."]),
    (["fisier", "file", "citeste din", "scrie in"], "fișiere", [
        "Deschide fișierul cu un context manager (with open(...)) ca să se închidă automat.",
        "Tratează cazul în care fișierul nu există (FileNotFoundError / verificarea lui fopen == NULL)."]),
    (["citeste", "citire", "input", "de la tastatura"], "citire date", [
        "input() întoarce mereu text — convertește explicit (int, float) și tratează valorile invalide.",
        "În C, verifică valoarea returnată de scanf."]),
    (["matrice", "matrici", "tablou bidimensional"], "matrice", [
        "Fixează convenția: matrice[linie][coloană].",
        "Două bucle imbricate: exterioara pe linii, interioara pe coloane."]),
    (["invers", "inversa", "reverse"], "inversare", [
        "Poți folosi doi indici care se apropie (început și sfârșit) și interschimba elementele.",
        "În Python, slicing-ul [::-1] e idiomatic — dar încearcă și varianta manuală pentru exercițiu."]),
    (["frecventa", "aparitii", "numara", "de cate ori"], "frecvență", [
        "Un dicționar valoare → număr de apariții rezolvă problema într-o singură parcurgere.",
        "În Python, collections.Counter face exact asta."]),
    (["clasa", "clase", "obiect", "poo", "constructor", "metoda"], "clase", [
        "Ce date reține obiectul (atribute) și ce poate face (metode)?",
        "Ce reguli trebuie să respecte starea lui? Pune validarea în metode (încapsulare).",
        "Scrie mai întâi cum vrei să folosești clasa (ex. cont.depune(100)), apoi implementeaz-o."]),
    (["recursiv", "recursivitate"], "recursivitate", [
        "Scrie întâi cazul de bază.",
        "Cum reduci problema la o variantă mai mică a ei?"]),
    (["senzor", "mqtt", "iot", "temperatura"], "IoT", [
        "Separă citirea senzorului, prelucrarea și transmiterea în funcții diferite.",
        "Cât de des trebuie trimise datele? Gândește-te la consumul de energie."]),
]

GENERIC_HINTS = [
    "Care sunt datele de intrare și ce trebuie să returnezi?",
    "Rezolvă întâi de mână un exemplu mic, apoi transformă pașii în cod.",
    "Împarte problema în funcții mici, fiecare cu un singur rol.",
]


def requirement_hints(text):
    t = norm(text)
    for keys, topic, hints in HINT_RULES:
        if any(k in t for k in keys):
            return topic, hints
    return None, GENERIC_HINTS


def _comment_text(line, lang):
    s = line.strip()
    if lang == "python" and s.startswith("#"):
        return s.lstrip("#").strip()
    if lang in ("c", "cpp"):
        if s.startswith("//"):
            return s[2:].strip()
        if s.startswith("/*") or s.startswith("*"):
            return s.strip("/* ").strip()
    return None


def _skeleton(lang, topic, hints):
    steps = ["citeste / primeste datele", "prelucreaza-le pas cu pas", "returneaza / afiseaza rezultatul"]
    if lang == "python":
        body = "\n".join(f"    # {i}. {s}" for i, s in enumerate(steps, 1))
        return f"def rezolva(date):\n{body}\n    ...\n"
    body = "\n".join(f"    // {i}. {s}" for i, s in enumerate(steps, 1))
    return f"int rezolva(/* date */) {{\n{body}\n    return 0;\n}}\n"


def find_requirements(code, lang):
    reqs = []
    for i, line in enumerate(code.splitlines(), 1):
        text = _comment_text(line, lang)
        if not text or len(text) < 6:
            continue
        t = norm(text)
        if any(m in t for m in REQUIREMENT_MARKERS):
            topic, hints = requirement_hints(text)
            reqs.append({"line": i, "text": text, "topic": topic, "hints": hints, "skeleton": _skeleton(lang, topic, hints)})
    return reqs


# ------------------------------------------------------- python analysis ---

def _sug(line, severity, title, detail, kind="improve"):
    return {"line": line, "severity": severity, "title": title, "detail": detail, "kind": kind}


class _PyVisitor(ast.NodeVisitor):
    def __init__(self, level):
        self.level = level
        self.out = []
        self.imported = {}
        self.used = set()
        self.func_stack = []

    def visit_Import(self, node):
        for a in node.names:
            self.imported[(a.asname or a.name).split(".")[0]] = node.lineno
        self.generic_visit(node)

    def visit_ImportFrom(self, node):
        for a in node.names:
            if a.name == "*":
                self.out.append(_sug(node.lineno, "warning", "Import cu *",
                                     f"„from {node.module} import *” aduce nume ascunse în spațiul tău de nume. Importă explicit ce folosești.", "fix"))
            else:
                self.imported[a.asname or a.name] = node.lineno
        self.generic_visit(node)

    def visit_Name(self, node):
        self.used.add(node.id)
        self.generic_visit(node)

    def visit_Attribute(self, node):
        root = node
        while isinstance(root, ast.Attribute):
            root = root.value
        if isinstance(root, ast.Name):
            self.used.add(root.id)
        self.generic_visit(node)

    def visit_ExceptHandler(self, node):
        if node.type is None:
            self.out.append(_sug(node.lineno, "warning", "„except:” gol",
                                 "Prinde orice, inclusiv bug-uri și Ctrl+C. Prinde excepția concretă pe care o aștepți (ex. ValueError).", "fix"))
        elif isinstance(node.type, ast.Name) and node.type.id == "Exception" and all(isinstance(b, ast.Pass) for b in node.body):
            self.out.append(_sug(node.lineno, "warning", "Eroare înghițită",
                                 "„except Exception: pass” ascunde problemele. Măcar afișează sau loghează eroarea.", "fix"))
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        for d in node.args.defaults + node.args.kw_defaults:
            if isinstance(d, (ast.List, ast.Dict, ast.Set)):
                self.out.append(_sug(node.lineno, "warning", "Argument implicit mutabil",
                                     f"În „{node.name}”, lista/dicționarul implicit e creat o singură dată și e partajat între apeluri. Folosește None și creează-l în funcție.", "fix"))
        body = [b for b in node.body if not (isinstance(b, ast.Expr) and isinstance(getattr(b, "value", None), ast.Constant) and isinstance(b.value.value, str))]
        if not body or all(isinstance(b, ast.Pass) or (isinstance(b, ast.Expr) and isinstance(b.value, ast.Constant) and b.value.value is Ellipsis) for b in body):
            self.out.append(_sug(node.lineno, "hint", f"„{node.name}” nu e implementată încă",
                                 "Începe cu cazul cel mai simplu și scrie un test mic pentru el. Uită-te la cerința din comentariu pentru indicii.", "complete"))
        length = (getattr(node, "end_lineno", node.lineno) or node.lineno) - node.lineno + 1
        if length > 35:
            self.out.append(_sug(node.lineno, "idea", "Funcție lungă",
                                 f"„{node.name}” are {length} linii. Încearcă să extragi pași în funcții mai mici (Single Responsibility)."))
        if ast.get_docstring(node) is None and length > 6 and self.level != "beginner":
            self.out.append(_sug(node.lineno, "idea", "Lipsește docstring-ul",
                                 f"Un rând care explică ce face „{node.name}”, ce primește și ce returnează ajută enorm la citire."))
        calls_self = any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == node.name for n in ast.walk(node))
        has_branch = any(isinstance(n, (ast.If, ast.IfExp)) for n in ast.walk(node))
        if calls_self and not has_branch:
            self.out.append(_sug(node.lineno, "warning", "Recursivitate fără caz de bază?",
                                 f"„{node.name}” se apelează pe sine, dar nu găsesc niciun if care să oprească recursivitatea.", "fix"))
        self.func_stack.append(node.name)
        self.generic_visit(node)
        self.func_stack.pop()

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Compare(self, node):
        for op, right in zip(node.ops, node.comparators):
            if isinstance(op, (ast.Eq, ast.NotEq)) and isinstance(right, ast.Constant) and right.value is None:
                self.out.append(_sug(node.lineno, "idea", "Comparație cu None",
                                     "Folosește „is None” / „is not None” — compară identitatea, nu egalitatea."))
        self.generic_visit(node)

    def visit_For(self, node):
        it = node.iter
        if (isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "range" and len(it.args) == 1
                and isinstance(it.args[0], ast.Call) and isinstance(it.args[0].func, ast.Name) and it.args[0].func.id == "len"):
            self.out.append(_sug(node.lineno, "idea", "range(len(...))",
                                 "Dacă ai nevoie de element, parcurge direct lista; dacă ai nevoie și de index, folosește enumerate()."))
        self.generic_visit(node)

    def visit_While(self, node):
        if isinstance(node.test, ast.Constant) and node.test.value is True:
            if not any(isinstance(n, (ast.Break, ast.Return)) for n in ast.walk(node)):
                self.out.append(_sug(node.lineno, "warning", "Buclă infinită",
                                     "„while True” fără break/return nu se va opri niciodată.", "fix"))
        self.generic_visit(node)

    def visit_Global(self, node):
        self.out.append(_sug(node.lineno, "idea", "Variabilă globală",
                             "Modificarea globalelor din funcții face codul greu de urmărit și de testat. Transmite valoarea ca parametru și returnează rezultatul."))
        self.generic_visit(node)

    def visit_Call(self, node):
        if isinstance(node.func, ast.Name) and node.func.id in ("eval", "exec"):
            self.out.append(_sug(node.lineno, "warning", f"{node.func.id}() este periculos",
                                 "Execută text arbitrar ca și cod. Pentru numere folosește int()/float(), pentru structuri ast.literal_eval.", "fix"))
        if isinstance(node.func, ast.Name) and node.func.id == "input" and not self.func_stack and self.level != "beginner":
            pass
        self.generic_visit(node)


def analyze_python(code, level):
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        msg = e.msg
        tr = {"invalid syntax": "sintaxă invalidă", "unexpected EOF while parsing": "fișierul s-a terminat neașteptat",
              "expected ':'": "lipsește „:”", "unterminated string literal": "șir de caractere neînchis"}
        for k, v in tr.items():
            if msg.startswith(k):
                msg = v
                break
        return [_sug(e.lineno or 1, "error", "Eroare de sintaxă", f"{msg} (linia {e.lineno}, coloana {e.offset}).", "fix")]
    v = _PyVisitor(level)
    v.visit(tree)
    for name, line in v.imported.items():
        if name not in v.used:
            v.out.append(_sug(line, "idea", f"Import nefolosit: {name}", "Îl poți șterge ca să păstrezi codul curat."))
    return v.out


# ----------------------------------------------------------- C/C++ analysis ---

DIAG_RE = re.compile(r"^main\.(?:c|cpp):(\d+):(\d+):\s+(warning|error|note):\s+(.*)$")


def analyze_c(code, lang, level):
    out = []
    cc = _compiler(lang)
    if cc:
        with tempfile.TemporaryDirectory(prefix="fulg_") as tmp:
            src = os.path.join(tmp, "main" + LANGS[lang])
            with open(src, "w", encoding="utf-8") as f:
                f.write(code)
            std = "-std=c11" if lang == "c" else "-std=c++17"
            try:
                p = subprocess.run([cc, *_extra_flags(lang), std, "-fsyntax-only", "-Wall", "-Wextra", "-fno-color-diagnostics", "main" + LANGS[lang]],
                                   capture_output=True, text=True, timeout=COMPILE_TIMEOUT, cwd=tmp)
                for line in p.stderr.splitlines():
                    m = DIAG_RE.match(line)
                    if m and m.group(3) != "note":
                        sev = "error" if m.group(3) == "error" else "warning"
                        out.append(_sug(int(m.group(1)), sev, "Eroare de compilare" if sev == "error" else "Avertisment compilator",
                                        m.group(4), "fix"))
            except subprocess.TimeoutExpired:
                pass
    lines = code.splitlines()
    joined = code
    for i, line in enumerate(lines, 1):
        s = line.strip()
        if re.search(r"\bgets\s*\(", s):
            out.append(_sug(i, "error", "gets() este nesigur", "Nu verifică dimensiunea buffer-ului (a fost eliminat din C11). Folosește fgets(buf, sizeof buf, stdin).", "fix"))
        if re.search(r'scanf\s*\(\s*"%s"', s):
            out.append(_sug(i, "warning", "scanf(\"%s\") fără limită", "Poate depăși buffer-ul. Specifică lățimea, ex. \"%49s\" pentru char[50].", "fix"))
        if lang == "cpp" and s.startswith("using namespace std"):
            out.append(_sug(i, "idea", "using namespace std", "OK pentru exerciții mici, dar în proiecte reale poate crea conflicte de nume. Preferă std:: explicit."))
        if "bits/stdc++.h" in s:
            out.append(_sug(i, "idea", "<bits/stdc++.h> nu e standard", "Funcționează doar cu GCC. Include doar header-ele de care ai nevoie (<vector>, <iostream>…)."))
        if lang == "cpp" and re.search(r"\bnew\s+\w", s) and "unique_ptr" not in joined and "shared_ptr" not in joined:
            out.append(_sug(i, "idea", "new manual", "În C++ modern preferă std::vector sau std::make_unique — memoria se eliberează automat (RAII)."))
    if re.search(r"\bmalloc\s*\(|\bcalloc\s*\(", joined) and "free(" not in joined:
        ln = next((i for i, l in enumerate(lines, 1) if re.search(r"\b[mc]alloc\s*\(", l)), 1)
        out.append(_sug(ln, "warning", "Memorie neeliberată", "Ai alocat cu malloc/calloc, dar nu găsesc niciun free() — memory leak.", "fix"))
    if lang == "cpp" and re.search(r"\bnew\b", joined) and "delete" not in joined and "unique_ptr" not in joined:
        ln = next((i for i, l in enumerate(lines, 1) if re.search(r"\bnew\b", l)), 1)
        out.append(_sug(ln, "warning", "new fără delete", "Obiectul alocat cu new nu este eliberat niciodată.", "fix"))
    empty_fn = r"\b(?:void|int|float|double|char|bool|long|short|unsigned|auto|size_t|std::\w+|string|[A-Z]\w*)\s*[*&]?\s+[*&]?(\w+)\s*\([^;{)]*\)\s*(?:const\s*)?\{\s*\}"
    for m in re.finditer(empty_fn, joined):
        if m.group(1) not in ("if", "while", "for", "switch", "main"):
            ln = joined[:m.start()].count("\n") + 1
            out.append(_sug(ln, "hint", f"„{m.group(1)}” nu e implementată încă", "Corpul funcției e gol. Pornește de la cel mai simplu caz.", "complete"))
    return out


# ---------------------------------------------------------------- facade ---

def analyze(lang, code, level="beginner"):
    if lang == "python":
        suggestions = analyze_python(code, level)
    elif lang in ("c", "cpp"):
        suggestions = analyze_c(code, lang, level)
    else:
        suggestions = []
    requirements = find_requirements(code, lang)
    seen, unique = set(), []
    for s in sorted(suggestions, key=lambda s: ({"error": 0, "warning": 1, "hint": 2, "idea": 3}[s["severity"]], s["line"])):
        key = (s["line"], s["title"])
        if key not in seen:
            seen.add(key)
            unique.append(s)
    counts = {k: sum(1 for s in unique if s["severity"] == k) for k in ("error", "warning", "hint", "idea")}
    if counts["error"]:
        summary = "Codul are erori care îl împiedică să ruleze — începe cu ele."
    elif counts["warning"]:
        summary = "Codul rulează probabil, dar are probleme care pot produce bug-uri."
    elif unique or requirements:
        summary = "Arată bine! Am câteva idei de îmbunătățire și indicii pentru cerințe."
    else:
        summary = "Nu am găsit probleme. Încearcă să-l rulezi cu mai multe date de test."
    return {"suggestions": unique, "requirements": requirements, "counts": counts, "summary": summary}