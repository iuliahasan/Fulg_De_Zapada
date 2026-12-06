"""
Baza de cunostinte a zonei de cercetare din Fulg de Zapada.

Fiecare concept are explicatii pas cu pas, o analogie (pentru incepatori), o sectiune de aprofundare
(pentru intermediar/avansat), un exemplu de cod, greseli frecvente si o intrebare de verificare (flashcard).
Regula pedagogica din documentatie: asistentul ghideaza, nu rezolva teme complet.
"""

import re
import unicodedata


def norm(text):
    text = unicodedata.normalize("NFKD", text or "")
    return "".join(c for c in text if not unicodedata.combining(c)).lower()


CONCEPTS = [
    {
        "id": "clase-obiecte", "area": "POO", "title": "Clase și obiecte",
        "keywords": ["clasa", "clase", "obiect", "obiecte", "instanta", "constructor", "__init__", "self", "this"],
        "summary": "O clasă este un șablon; un obiect este o instanță concretă construită după acel șablon.",
        "analogy": "Clasa e rețeta de cozonac; fiecare cozonac copt după rețetă e un obiect. Toți au aceleași ingrediente (atribute), dar fiecare poate avea altă umplutură (valori).",
        "steps": [
            "Identifică „lucrul” din problemă (Student, Cont, Senzor) — acesta devine o clasă.",
            "Stabilește ce știe obiectul despre el însuși: atributele (nume, sold, temperatură).",
            "Stabilește ce poate face: metodele (depune(), citeste()).",
            "Constructorul (__init__ în Python, numele clasei în C++) inițializează atributele la crearea obiectului.",
            "Creezi obiecte și le trimiți mesaje: cont.depune(100).",
        ],
        "deeper": "Atributele de instanță aparțin fiecărui obiect, cele de clasă sunt partajate. În C++ obiectele pot trăi pe stivă (durată automată) sau în heap (new/delete, ideal prin smart pointers), iar în Python totul e referință către obiecte din heap.",
        "example": {"lang": "python", "code": "class Cont:\n    def __init__(self, titular, sold=0):\n        self.titular = titular\n        self.sold = sold\n\n    def depune(self, suma):\n        self.sold += suma\n\n\ncont = Cont(\"Ana\")\ncont.depune(150)\nprint(cont.titular, cont.sold)\n"},
        "pitfalls": ["Uiți self ca prim parametru al metodelor în Python.", "Confunzi atributele de clasă (partajate) cu cele de instanță."],
        "quiz": {"q": "Ce face constructorul unei clase?", "options": ["Distruge obiectul", "Inițializează starea unui obiect nou", "Copiază clasa", "Declară o metodă statică"], "answer": 1, "why": "Constructorul rulează la crearea obiectului și îi setează atributele inițiale."},
        "related": ["incapsulare", "mostenire"],
    },
    {
        "id": "incapsulare", "area": "POO", "title": "Încapsularea",
        "keywords": ["incapsulare", "encapsulation", "private", "privat", "getter", "setter", "protected", "ascundere", "acces"],
        "summary": "Încapsularea ascunde starea internă a unui obiect și permite modificarea ei doar prin metode controlate.",
        "analogy": "Un bancomat: nu umbli direct în seiful cu bani, ci folosești doar butoanele (interfața). Banca decide regulile.",
        "steps": [
            "Marchează datele interne ca private (private în C++/Java, prefix _ sau __ în Python).",
            "Expune doar operațiile necesare: metode publice care respectă regulile (ex. sold ≥ 0).",
            "Validează datele în acele metode, nu în codul care folosește obiectul.",
            "Astfel poți schimba implementarea internă fără să strici codul celorlalți.",
        ],
        "deeper": "Încapsularea protejează invarianții clasei. Getteri/setteri pentru fiecare atribut nu înseamnă automat încapsulare — dacă setter-ul acceptă orice valoare, ai doar un câmp public deghizat. În Python, @property oferă acces controlat cu sintaxă de atribut.",
        "example": {"lang": "python", "code": "class Termometru:\n    def __init__(self):\n        self._celsius = 0.0\n\n    @property\n    def celsius(self):\n        return self._celsius\n\n    @celsius.setter\n    def celsius(self, valoare):\n        if valoare < -273.15:\n            raise ValueError(\"Sub zero absolut!\")\n        self._celsius = valoare\n\n\nt = Termometru()\nt.celsius = 21.5\nprint(t.celsius)\n"},
        "pitfalls": ["Setteri care nu validează nimic.", "Returnarea unei referințe la o listă internă care apoi e modificată din afară."],
        "quiz": {"q": "Care e scopul principal al încapsulării?", "options": ["Cod mai scurt", "Protejarea stării interne și a regulilor obiectului", "Viteză mai mare", "Moștenire multiplă"], "answer": 1, "why": "Accesul controlat păstrează invarianții clasei valizi."},
        "related": ["clase-obiecte", "abstractizare"],
    },
    {
        "id": "mostenire", "area": "POO", "title": "Moștenirea",
        "keywords": ["mostenire", "inheritance", "extends", "superclasa", "subclasa", "clasa parinte", "clasa derivata", "super", "derivare"],
        "summary": "Moștenirea permite unei clase derivate să preia atributele și comportamentul unei clase de bază și să le extindă.",
        "analogy": "Un „Telefon” știe să sune. Un „Smartphone” e tot un telefon (sună), dar știe în plus să ruleze aplicații.",
        "steps": [
            "Verifică relația „ESTE UN”: un Câine ESTE UN Animal? Atunci moștenirea are sens.",
            "Pune comportamentul comun în clasa de bază.",
            "Clasa derivată adaugă sau suprascrie (override) metode.",
            "Apelează constructorul părintelui (super().__init__ / lista de inițializare în C++).",
        ],
        "deeper": "Preferă compoziția („ARE UN”) când relația nu e clar „ESTE UN” — ierarhiile adânci devin fragile. Principiul substituției Liskov cere ca o subclasă să poată înlocui baza fără surprize.",
        "example": {"lang": "cpp", "code": "#include <iostream>\n#include <string>\n\nclass Animal {\npublic:\n    explicit Animal(std::string n) : nume(std::move(n)) {}\n    virtual ~Animal() = default;\n    virtual std::string sunet() const { return \"...\"; }\n    std::string nume;\n};\n\nclass Caine : public Animal {\npublic:\n    using Animal::Animal;\n    std::string sunet() const override { return \"Ham!\"; }\n};\n\nint main() {\n    Caine c(\"Rex\");\n    std::cout << c.nume << \": \" << c.sunet() << \"\\n\";\n}\n"},
        "pitfalls": ["Moștenire folosită doar pentru a refolosi cod, fără relație „ESTE UN”.", "Destructor ne-virtual în clasa de bază (C++)."],
        "quiz": {"q": "Ce relație trebuie să existe pentru a folosi moștenirea?", "options": ["ARE UN", "ESTE UN", "FOLOSEȘTE UN", "CREEAZĂ UN"], "answer": 1, "why": "Moștenirea modelează specializarea: subclasa ESTE UN tip al bazei."},
        "related": ["polimorfism", "solid"],
    },
    {
        "id": "polimorfism", "area": "POO", "title": "Polimorfismul",
        "keywords": ["polimorfism", "polymorphism", "override", "suprascriere", "virtual", "supraincarcare", "overload", "dynamic dispatch"],
        "summary": "Polimorfismul permite ca același apel să se comporte diferit în funcție de tipul real al obiectului.",
        "analogy": "Spui „Pornește!” unei mașini, unui laptop și unei mașini de spălat — fiecare înțelege comanda în felul lui.",
        "steps": [
            "Definești o interfață comună (o metodă în clasa de bază, ex. aria()).",
            "Fiecare subclasă o implementează diferit (Cerc, Pătrat).",
            "Codul client lucrează cu tipul de bază: for f in figuri: f.aria().",
            "La rulare se alege automat implementarea corectă (legare dinamică).",
        ],
        "deeper": "Polimorfism de subtip (override, virtual), ad-hoc (supraîncărcare de funcții/operatori) și parametric (template-uri C++, generics). În Python, duck typing oferă polimorfism fără ierarhii: contează doar să existe metoda.",
        "example": {"lang": "python", "code": "import math\n\nclass Figura:\n    def aria(self):\n        raise NotImplementedError\n\nclass Cerc(Figura):\n    def __init__(self, r):\n        self.r = r\n    def aria(self):\n        return math.pi * self.r ** 2\n\nclass Patrat(Figura):\n    def __init__(self, l):\n        self.l = l\n    def aria(self):\n        return self.l ** 2\n\nfor f in [Cerc(1), Patrat(3)]:\n    print(type(f).__name__, round(f.aria(), 2))\n"},
        "pitfalls": ["În C++ uiți cuvântul virtual și se apelează mereu metoda bazei.", "Lanțuri de if isinstance(...) în loc de metode polimorfice."],
        "quiz": {"q": "Ce înlocuiește elegant un lanț lung de if type == ...?", "options": ["O buclă while", "Polimorfismul", "O variabilă globală", "Recursivitatea"], "answer": 1, "why": "Fiecare tip își poartă comportamentul, deci nu mai e nevoie să-l testezi manual."},
        "related": ["mostenire", "abstractizare"],
    },
    {
        "id": "abstractizare", "area": "POO", "title": "Abstractizarea",
        "keywords": ["abstractizare", "abstract", "interfata", "interface", "pur virtual", "abstraction"],
        "summary": "Abstractizarea expune doar ce face un obiect, ascunzând cum face.",
        "analogy": "Conduci o mașină cu volan și pedale fără să știi cum funcționează injecția — interfața e abstracția.",
        "steps": [
            "Gândește în termeni de responsabilități: ce trebuie să ofere componenta?",
            "Definește o clasă abstractă / interfață cu metodele necesare (fără implementare).",
            "Implementările concrete respectă contractul.",
            "Codul client depinde de abstracție, nu de implementare.",
        ],
        "deeper": "În Python: modulul abc și @abstractmethod; în C++: metode pur virtuale (= 0). Abstracțiile bune sunt mici și stabile; abstracțiile premature complică inutil codul.",
        "example": {"lang": "python", "code": "from abc import ABC, abstractmethod\n\nclass Stocare(ABC):\n    @abstractmethod\n    def salveaza(self, cheie, valoare): ...\n\nclass StocareMemorie(Stocare):\n    def __init__(self):\n        self.date = {}\n    def salveaza(self, cheie, valoare):\n        self.date[cheie] = valoare\n\ns = StocareMemorie()\ns.salveaza(\"nota\", 10)\nprint(s.date)\n"},
        "pitfalls": ["Interfețe uriașe cu metode pe care nimeni nu le folosește.", "Abstracții create „pentru viitor” fără nevoie reală."],
        "quiz": {"q": "Poți instanția direct o clasă abstractă?", "options": ["Da, oricând", "Nu, doar subclase concrete", "Doar în C++", "Doar dacă are constructor"], "answer": 1, "why": "Clasa abstractă descrie un contract incomplet; doar implementările concrete pot fi create."},
        "related": ["polimorfism", "solid"],
    },
    {
        "id": "solid", "area": "Principii de proiectare", "title": "Principiile SOLID",
        "keywords": ["solid", "principii", "principiile", "proiectare", "single responsibility", "open closed", "liskov", "dependency inversion", "interface segregation", "srp", "design"],
        "summary": "Cinci principii care fac codul orientat pe obiecte ușor de extins, testat și întreținut.",
        "analogy": "Ca într-o bucătărie bine organizată: fiecare om are un rol, poți adăuga o rețetă nouă fără să reconstruiești bucătăria.",
        "steps": [
            "S — Single Responsibility: o clasă are un singur motiv să se schimbe.",
            "O — Open/Closed: deschisă pentru extindere, închisă pentru modificare (adaugi clase noi, nu editezi if-uri).",
            "L — Liskov: o subclasă poate înlocui baza fără să strice comportamentul.",
            "I — Interface Segregation: mai multe interfețe mici în loc de una uriașă.",
            "D — Dependency Inversion: depinzi de abstracții; dependențele se injectează din afară.",
        ],
        "deeper": "SOLID nu e un scop în sine: aplică-l când simți durerea (clase care se schimbă des, teste greu de scris). Dependency Injection face codul testabil — poți înlocui o bază de date reală cu una falsă în teste.",
        "example": {"lang": "python", "code": "class Notificator:\n    def trimite(self, mesaj): ...\n\nclass Email(Notificator):\n    def trimite(self, mesaj):\n        print(\"email:\", mesaj)\n\nclass ServiciuNote:\n    # D: primeste abstractia, nu creeaza singur un Email\n    def __init__(self, notificator: Notificator):\n        self.notificator = notificator\n\n    def publica(self, student, nota):\n        self.notificator.trimite(f\"{student} a primit {nota}\")\n\nServiciuNote(Email()).publica(\"Ana\", 10)\n"},
        "pitfalls": ["Clase „Manager” care fac totul.", "Aplicarea mecanică, cu zeci de interfețe inutile."],
        "quiz": {"q": "Ce spune principiul Single Responsibility?", "options": ["O clasă are o singură metodă", "O clasă are un singur motiv să se schimbe", "Un program are o singură clasă", "Fiecare metodă are un singur parametru"], "answer": 1, "why": "Responsabilitatea unică se măsoară în motive de schimbare, nu în număr de metode."},
        "related": ["design-patterns", "abstractizare"],
    },
    {
        "id": "design-patterns", "area": "Principii de proiectare", "title": "Șabloane de proiectare",
        "keywords": ["design pattern", "sablon", "sabloane", "pattern", "singleton", "factory", "observer", "strategy", "decorator", "mvc"],
        "summary": "Soluții reutilizabile, cu nume, pentru probleme de proiectare care apar des.",
        "analogy": "Ca rețetele clasice: nu reinventezi maioneza, aplici o tehnică verificată și toată lumea înțelege ce ai făcut.",
        "steps": [
            "Identifică problema: creare de obiecte, structură sau comportament?",
            "Creaționale: Factory (cine creează obiectul), Singleton (o singură instanță — cu grijă!).",
            "Structurale: Adapter, Decorator (adaugi comportament fără a modifica clasa).",
            "Comportamentale: Strategy (algoritm interschimbabil), Observer (abonare la evenimente).",
            "Folosește numele șablonului în cod și documentație — comunică intenția.",
        ],
        "deeper": "Singleton e adesea o variabilă globală deghizată și îngreunează testarea. Strategy + Dependency Injection rezolvă multe probleme elegant. În Python, multe șabloane devin triviale (funcțiile sunt obiecte de primă clasă).",
        "example": {"lang": "python", "code": "class Observabil:\n    def __init__(self):\n        self.abonati = []\n    def aboneaza(self, f):\n        self.abonati.append(f)\n    def notifica(self, eveniment):\n        for f in self.abonati:\n            f(eveniment)\n\nsenzor = Observabil()\nsenzor.aboneaza(lambda e: print(\"Dashboard:\", e))\nsenzor.aboneaza(lambda e: print(\"Alerta:\", e))\nsenzor.notifica(\"temperatura 31°C\")\n"},
        "pitfalls": ["Șabloane aplicate fără problemă reală.", "Singleton-uri care ascund dependențe."],
        "quiz": {"q": "Ce șablon folosești ca să schimbi algoritmul de sortare la rulare?", "options": ["Singleton", "Strategy", "Adapter", "Iterator"], "answer": 1, "why": "Strategy încapsulează o familie de algoritmi interschimbabili."},
        "related": ["solid", "polimorfism"],
    },
    {
        "id": "recursivitate", "area": "Algoritmi", "title": "Recursivitatea",
        "keywords": ["recursivitate", "recursiv", "recursie", "recursion", "caz de baza", "factorial", "fibonacci", "hanoi"],
        "summary": "O funcție recursivă se apelează pe ea însăși pe o problemă mai mică, până ajunge la un caz de bază.",
        "analogy": "Păpușile Matrioșka: deschizi una și găsești una mai mică, până la cea mai mică ce nu se mai deschide (cazul de bază).",
        "steps": [
            "Scrie mai întâi cazul de bază: când se oprește recursivitatea?",
            "Exprimă problema în funcție de o variantă mai mică a ei.",
            "Asigură-te că fiecare apel se apropie de cazul de bază.",
            "Verifică pe hârtie pentru un input mic (n = 3).",
        ],
        "deeper": "Fiecare apel ocupă un cadru pe stivă — recursivitatea adâncă poate da stack overflow (Python are limită ~1000). Recursivitatea cu subprobleme suprapuse (Fibonacci naiv, O(2^n)) se rezolvă cu memoizare sau programare dinamică.",
        "example": {"lang": "python", "code": "def suma_cifre(n):\n    if n < 10:          # cazul de baza\n        return n\n    return n % 10 + suma_cifre(n // 10)\n\nprint(suma_cifre(2026))\n"},
        "pitfalls": ["Lipsa cazului de bază → recursivitate infinită.", "Fibonacci recursiv naiv pentru n mare."],
        "quiz": {"q": "Ce se întâmplă dacă lipsește cazul de bază?", "options": ["Funcția returnează 0", "Recursivitate infinită / stack overflow", "Compilatorul îl adaugă automat", "Nimic"], "answer": 1, "why": "Fără condiție de oprire, apelurile se adună pe stivă până la epuizarea ei."},
        "related": ["complexitate", "structuri-date"],
    },
    {
        "id": "complexitate", "area": "Algoritmi", "title": "Complexitatea algoritmilor (O mare)",
        "keywords": ["complexitate", "big o", "o mare", "o(n)", "eficienta", "timp de executie", "notatia o", "logaritmic", "patratic"],
        "summary": "Notația O descrie cum crește timpul (sau memoria) unui algoritm când crește dimensiunea datelor.",
        "analogy": "Să cauți un nume într-o agendă sortată (deschizi la mijloc — O(log n)) vs. într-un teanc amestecat de bilețele (O(n)).",
        "steps": [
            "Numără operațiile dominante în funcție de n (de obicei buclele).",
            "O buclă peste n elemente → O(n); două bucle imbricate → O(n²).",
            "Înjumătățirea problemei la fiecare pas → O(log n).",
            "Ignoră constantele și termenii mici: 3n² + 5n → O(n²).",
        ],
        "deeper": "Distinge cazul cel mai rău, mediu și amortizat (append în listă Python e O(1) amortizat). Pentru n = 10⁶, O(n²) înseamnă ~10¹² operații — imposibil; O(n log n) ~ 2·10⁷ — instant.",
        "example": {"lang": "python", "code": "def are_duplicate_lent(lista):      # O(n^2)\n    for i in range(len(lista)):\n        for j in range(i + 1, len(lista)):\n            if lista[i] == lista[j]:\n                return True\n    return False\n\ndef are_duplicate_rapid(lista):     # O(n)\n    return len(set(lista)) != len(lista)\n\nprint(are_duplicate_lent([1, 2, 3, 2]), are_duplicate_rapid([1, 2, 3, 2]))\n"},
        "pitfalls": ["`x in lista` într-o buclă e tot O(n²) — folosește set.", "Concatenarea repetată de șiruri în buclă."],
        "quiz": {"q": "Ce complexitate are căutarea binară?", "options": ["O(1)", "O(log n)", "O(n)", "O(n²)"], "answer": 1, "why": "La fiecare pas spațiul de căutare se înjumătățește."},
        "related": ["sortare", "structuri-date"],
    },
    {
        "id": "sortare", "area": "Algoritmi", "title": "Algoritmi de sortare",
        "keywords": ["sortare", "sorteaza", "sortez", "sort", "bubble", "quicksort", "merge sort", "mergesort", "insertion", "ordonare", "crescator", "descrescator"],
        "summary": "Sortarea aranjează elementele într-o ordine; algoritmii diferă prin viteză, memorie și stabilitate.",
        "analogy": "Cum aranjezi cărțile de joc în mână: iei câte una și o inserezi la locul ei — asta e insertion sort.",
        "steps": [
            "Simpli, O(n²): bubble, selection, insertion — buni pentru înțelegere și liste mici.",
            "Divide et impera, O(n log n): merge sort (stabil, memorie extra) și quicksort (rapid în medie).",
            "În practică folosești sortarea din bibliotecă: sorted() / std::sort.",
            "Gândește-te dacă ai nevoie de stabilitate (elementele egale își păstrează ordinea).",
        ],
        "deeper": "Python folosește Timsort (stabil, O(n log n), excelent pe date parțial sortate). Quicksort are cazul cel mai rău O(n²) la pivot prost ales. Sortările prin comparație nu pot coborî sub Ω(n log n); counting/radix sort ocolesc limita pentru chei întregi mici.",
        "example": {"lang": "python", "code": "studenti = [(\"Ana\", 9.5), (\"Dan\", 8.0), (\"Ion\", 9.5)]\n\n# sortare dupa nota descrescator, apoi dupa nume\nordonati = sorted(studenti, key=lambda s: (-s[1], s[0]))\nfor nume, nota in ordonati:\n    print(nume, nota)\n"},
        "pitfalls": ["Modificarea listei în timp ce o parcurgi.", "Folosirea list.sort() și așteptarea unei valori returnate (returnează None)."],
        "quiz": {"q": "Care sortare este stabilă și garantat O(n log n)?", "options": ["Quicksort", "Merge sort", "Bubble sort", "Selection sort"], "answer": 1, "why": "Merge sort împarte și interclasează, păstrând ordinea elementelor egale."},
        "related": ["complexitate", "recursivitate"],
    },
    {
        "id": "structuri-date", "area": "Structuri de date", "title": "Structuri de date fundamentale",
        "keywords": ["structuri de date", "structura de date", "stiva", "stack", "coada", "queue", "lista", "liste", "vector", "dictionar", "hash", "arbore", "graf", "tablou", "array", "set", "multime"],
        "summary": "Alegerea structurii potrivite (listă, stivă, coadă, dicționar, arbore) decide cât de simplu și rapid e programul.",
        "analogy": "Stiva e un teanc de farfurii (iei de sus), coada e rândul la cantină (primul venit, primul servit), dicționarul e un cuier cu etichete.",
        "steps": [
            "Ce operație faci cel mai des: acces după poziție, căutare după cheie, inserare la capăt?",
            "Listă/vector: acces O(1) după index, căutare O(n).",
            "Dicționar/hash map: căutare după cheie O(1) în medie.",
            "Stivă (LIFO) pentru undo/recursivitate; coadă (FIFO) pentru procesare în ordine (BFS).",
            "Arbori pentru date ierarhice sau sortate; grafuri pentru relații (rețele, hărți).",
        ],
        "deeper": "În Python, collections.deque oferă cozi O(1) la ambele capete (list.pop(0) e O(n)). În C++ alegi între vector, deque, list, unordered_map și map (arbore roșu-negru, ordonat, O(log n)).",
        "example": {"lang": "python", "code": "from collections import deque\n\n# verificarea parantezelor cu o stiva\ndef echilibrat(expr):\n    stiva = []\n    perechi = {')': '(', ']': '[', '}': '{'}\n    for c in expr:\n        if c in '([{':\n            stiva.append(c)\n        elif c in perechi:\n            if not stiva or stiva.pop() != perechi[c]:\n                return False\n    return not stiva\n\nprint(echilibrat(\"(a[b]{c})\"), echilibrat(\"(]\"))\n\ncoada = deque([\"Ana\", \"Dan\"])\ncoada.append(\"Ion\")\nprint(coada.popleft())\n"},
        "pitfalls": ["list.pop(0) într-o buclă (O(n) per operație).", "Căutare repetată într-o listă în loc de set/dict."],
        "quiz": {"q": "Ce structură folosești pentru „primul venit, primul servit”?", "options": ["Stivă", "Coadă", "Arbore", "Dicționar"], "answer": 1, "why": "Coada (FIFO) scoate elementele în ordinea în care au intrat."},
        "related": ["complexitate", "recursivitate"],
    },
    {
        "id": "pointeri", "area": "C/C++", "title": "Pointeri și memorie în C/C++",
        "keywords": ["pointer", "pointeri", "adresa", "referinta", "malloc", "free", "new", "delete", "memorie", "heap", "stack", "segmentation fault", "segfault", "memory leak", "smart pointer", "unique_ptr"],
        "summary": "Un pointer reține o adresă de memorie; îți dă control direct, dar și responsabilitatea de a gestiona memoria.",
        "analogy": "Pointerul e adresa scrisă pe un plic, nu casa în sine. Dacă casa e demolată (free) și tu încă mergi la adresă — dangling pointer.",
        "steps": [
            "&x îți dă adresa lui x; *p îți dă valoarea de la adresa p.",
            "Memoria alocată dinamic (malloc/new) trebuie eliberată (free/delete) exact o dată.",
            "Inițializează pointerii (NULL / nullptr) și verifică-i înainte de folosire.",
            "În C++ modern folosește std::unique_ptr / std::vector în loc de new/delete manual.",
        ],
        "deeper": "RAII leagă durata resursei de un obiect pe stivă — destructorul eliberează automat. Comportamentul nedefinit (citire după free, depășirea limitelor) poate „funcționa” azi și crăpa mâine; AddressSanitizer (-fsanitize=address) îl prinde.",
        "example": {"lang": "c", "code": "#include <stdio.h>\n#include <stdlib.h>\n\nint main(void) {\n    int n = 5;\n    int *v = malloc(n * sizeof *v);\n    if (v == NULL) return 1;\n\n    for (int i = 0; i < n; i++) v[i] = i * i;\n    for (int i = 0; i < n; i++) printf(\"%d \", v[i]);\n    printf(\"\\n\");\n\n    free(v);\n    v = NULL;\n    return 0;\n}\n"},
        "pitfalls": ["Memory leak: malloc fără free.", "Folosirea pointerului după free.", "Depășirea limitelor unui tablou."],
        "quiz": {"q": "Ce returnează *p dacă p este un pointer la int?", "options": ["Adresa lui p", "Valoarea int de la adresa reținută în p", "Dimensiunea lui p", "NULL"], "answer": 1, "why": "Operatorul * dereferențiază pointerul, adică accesează valoarea de la acea adresă."},
        "related": ["structuri-date", "exceptii"],
    },
    {
        "id": "exceptii", "area": "Programare", "title": "Tratarea excepțiilor",
        "keywords": ["exceptie", "exceptii", "exception", "try", "except", "catch", "throw", "raise", "eroare", "erori", "finally"],
        "summary": "Excepțiile separă tratarea erorilor de logica normală a programului.",
        "analogy": "Un plan B: încerci să mergi cu metroul (try); dacă e grevă (excepție), iei autobuzul (except).",
        "steps": [
            "Pune în try doar codul care poate eșua.",
            "Prinde excepții specifice (ValueError, FileNotFoundError), nu orice.",
            "Tratează eroarea acolo unde știi ce să faci cu ea; altfel las-o să urce.",
            "Folosește finally / with pentru eliberarea resurselor (fișiere, conexiuni).",
        ],
        "deeper": "„except:” gol înghite și KeyboardInterrupt sau bug-uri reale. Excepțiile nu sunt pentru controlul fluxului normal. În C++ aruncă prin valoare și prinde prin referință const.",
        "example": {"lang": "python", "code": "def citeste_nota(text):\n    try:\n        nota = float(text)\n    except ValueError:\n        print(f\"'{text}' nu e un numar\")\n        return None\n    if not 1 <= nota <= 10:\n        raise ValueError(\"Nota trebuie sa fie intre 1 si 10\")\n    return nota\n\nprint(citeste_nota(\"9.5\"))\nprint(citeste_nota(\"zece\"))\n"},
        "pitfalls": ["except: gol sau except Exception: pass.", "Blocuri try enorme care ascund sursa erorii."],
        "quiz": {"q": "De ce e periculos un „except:” gol?", "options": ["E mai lent", "Prinde orice, inclusiv bug-uri și întreruperi", "Nu compilează", "Șterge stiva"], "answer": 1, "why": "Ascunde erori pe care nu le-ai anticipat, făcând depanarea foarte grea."},
        "related": ["pointeri", "clase-obiecte"],
    },
    {
        "id": "retele", "area": "Rețelistică", "title": "Modelul OSI și TCP/IP",
        "keywords": ["osi", "tcp", "udp", "ip", "retea", "retele", "protocol", "socket", "http", "dns", "subnet", "router", "port", "nivel", "straturi"],
        "summary": "Comunicarea în rețea e organizată pe niveluri; fiecare nivel rezolvă o problemă și o servește pe cea de deasupra.",
        "analogy": "Trimiterea unei scrisori: scrii mesajul (aplicație), îl pui în plic cu adresă (rețea), poștașul îl duce fizic (legătură de date + fizic).",
        "steps": [
            "Fizic & legătură de date: biți pe fir/unde radio, adrese MAC, switch-uri.",
            "Rețea (IP): adresare și rutare între rețele.",
            "Transport: TCP (sigur, ordonat, cu conexiune) vs. UDP (rapid, fără garanții).",
            "Aplicație: HTTP, DNS, MQTT — protocoalele pe care le folosesc programele.",
        ],
        "deeper": "TCP face three-way handshake (SYN, SYN-ACK, ACK), control de flux și de congestie. UDP e preferat pentru streaming, jocuri, DNS. Un socket = IP + port + protocol.",
        "example": {"lang": "python", "code": "import socket\n\n# afla adresa IP a unui nume de domeniu (DNS)\nfor nume in [\"localhost\"]:\n    print(nume, \"->\", socket.gethostbyname(nume))\n"},
        "pitfalls": ["Confuzia dintre adresă IP și port.", "Presupunerea că UDP livrează pachetele în ordine."],
        "quiz": {"q": "Ce protocol garantează livrarea ordonată a datelor?", "options": ["UDP", "TCP", "IP", "Ethernet"], "answer": 1, "why": "TCP numerotează segmentele, confirmă recepția și retransmite ce se pierde."},
        "related": ["iot"],
    },
    {
        "id": "iot", "area": "IoT", "title": "Internet of Things (IoT)",
        "keywords": ["iot", "internet of things", "senzor", "senzori", "mqtt", "arduino", "raspberry", "esp32", "microcontroler", "actuator", "smart home"],
        "summary": "IoT conectează dispozitive fizice (senzori, actuatoare) la rețea ca să colecteze date și să acționeze automat.",
        "analogy": "Un sistem nervos: senzorii sunt simțurile, rețeaua sunt nervii, serverul e creierul, actuatoarele sunt mușchii.",
        "steps": [
            "Dispozitivul citește senzori (temperatură, mișcare) pe un microcontroler (ESP32, Arduino).",
            "Datele sunt trimise printr-un protocol ușor, de obicei MQTT (publish/subscribe).",
            "Un broker MQTT distribuie mesajele către abonați (dashboard, bază de date).",
            "Regulile/aplicația decid acțiuni: pornește ventilatorul, trimite alertă.",
        ],
        "deeper": "MQTT are niveluri de QoS (0, 1, 2) și topicuri ierarhice (casa/sufragerie/temperatura). Constrângeri tipice: energie, memorie, conectivitate intermitentă, securitate (TLS, autentificare dispozitive).",
        "example": {"lang": "python", "code": "import random\n\n# simulare: senzor care publica pe un topic MQTT\ndef citeste_senzor():\n    return round(20 + random.random() * 5, 1)\n\nfor _ in range(3):\n    valoare = citeste_senzor()\n    topic = \"casa/sufragerie/temperatura\"\n    print(f\"publish {topic} -> {valoare}\")\n"},
        "pitfalls": ["Dispozitive fără autentificare expuse pe internet.", "Trimiterea datelor prea des, consumând bateria."],
        "quiz": {"q": "Ce model de comunicare folosește MQTT?", "options": ["Request/response", "Publish/subscribe", "Peer-to-peer", "Broadcast fizic"], "answer": 1, "why": "Dispozitivele publică pe topicuri, iar clienții se abonează prin broker."},
        "related": ["retele"],
    },
    {
        "id": "sql", "area": "Baze de date", "title": "SQL și JOIN-uri",
        "keywords": ["sql", "join", "select", "baza de date", "baze de date", "tabel", "interogare", "query", "oracle", "cheie primara", "cheie straina", "group by", "normalizare"],
        "summary": "SQL interoghează date relaționale; JOIN-urile combină rânduri din tabele legate prin chei.",
        "analogy": "Două liste: elevi și note. JOIN e când pui alături, pe același rând, numele elevului și nota lui, potrivind după ID.",
        "steps": [
            "Fiecare tabel are o cheie primară; legăturile se fac prin chei străine.",
            "INNER JOIN păstrează doar rândurile care au corespondent în ambele tabele.",
            "LEFT JOIN păstrează tot din stânga, cu NULL unde lipsește corespondentul.",
            "GROUP BY + funcții de agregare (COUNT, AVG) pentru statistici.",
        ],
        "deeper": "Ordinea logică de execuție: FROM/JOIN → WHERE → GROUP BY → HAVING → SELECT → ORDER BY. Indexurile accelerează căutările dar încetinesc scrierile. Folosește mereu parametri legați (:1, ?) — previn SQL injection.",
        "example": {"lang": "python", "code": "import sqlite3\n\ndb = sqlite3.connect(\":memory:\")\ndb.executescript('''\nCREATE TABLE studenti(id INTEGER PRIMARY KEY, nume TEXT);\nCREATE TABLE note(student_id INT, nota REAL);\nINSERT INTO studenti VALUES (1,'Ana'),(2,'Dan'),(3,'Ion');\nINSERT INTO note VALUES (1,9.5),(1,10),(2,7);\n''')\nfor rand in db.execute('''\n    SELECT s.nume, COUNT(n.nota), AVG(n.nota)\n    FROM studenti s LEFT JOIN note n ON n.student_id = s.id\n    GROUP BY s.id'''):\n    print(rand)\n"},
        "pitfalls": ["Concatenarea input-ului în SQL (SQL injection).", "Uitarea condiției de JOIN → produs cartezian."],
        "quiz": {"q": "Ce JOIN păstrează toți studenții, chiar și cei fără note?", "options": ["INNER JOIN", "LEFT JOIN (studenti la stânga)", "CROSS JOIN", "Niciunul"], "answer": 1, "why": "LEFT JOIN păstrează toate rândurile din tabelul din stânga."},
        "related": ["complexitate"],
    },
    {
        "id": "algoritm-genetic", "area": "Algoritmi", "title": "Algoritmi genetici",
        "keywords": ["algoritm genetic", "algoritmi genetici", "genetic", "cromozom", "mutatie", "crossover", "fitness", "evolutie", "populatie", "selectie naturala"],
        "summary": "O metaheuristică inspirată din evoluție: o populație de soluții se îmbunătățește prin selecție, încrucișare și mutație.",
        "analogy": "Ca la ameliorarea plantelor: păstrezi cele mai bune exemplare, le încrucișezi și, din când în când, apare o mutație utilă.",
        "steps": [
            "Codifici o soluție ca un cromozom (ex. șir de biți: modulul i intră sau nu în plan).",
            "Definești funcția de fitness — cât de bună e o soluție.",
            "Selectezi părinții cei mai buni, îi încrucișezi (crossover) și aplici mutații rare.",
            "Repeți pentru mai multe generații și păstrezi cea mai bună soluție.",
        ],
        "deeper": "Parametrii (mărimea populației, rata de mutație, elitismul) controlează echilibrul explorare/exploatare. Mutația prea mică → convergență prematură; prea mare → căutare aleatoare. Fulg de Zăpadă folosește exact asta în modul „Plan de studiu”.",
        "example": {"lang": "python", "code": "import random\n\nTINTA = [1, 0, 1, 1, 0, 1, 0, 1]\nfitness = lambda c: sum(a == b for a, b in zip(c, TINTA))\n\npop = [[random.randint(0, 1) for _ in TINTA] for _ in range(10)]\nfor gen in range(20):\n    pop.sort(key=fitness, reverse=True)\n    parinti = pop[:5]\n    copii = []\n    while len(copii) < 5:\n        p1, p2 = random.sample(parinti, 2)\n        t = random.randint(1, len(TINTA) - 1)\n        copil = p1[:t] + p2[t:]\n        if random.random() < 0.1:\n            i = random.randrange(len(copil))\n            copil[i] ^= 1\n        copii.append(copil)\n    pop = parinti + copii\n\nprint(\"cel mai bun:\", max(pop, key=fitness), fitness(max(pop, key=fitness)))\n"},
        "pitfalls": ["Funcție de fitness care nu diferențiază soluțiile.", "Lipsa elitismului — pierzi cea mai bună soluție."],
        "quiz": {"q": "Rolul mutației într-un algoritm genetic este:", "options": ["Să sorteze populația", "Să mențină diversitatea și să evite blocarea", "Să calculeze fitness-ul", "Să elimine părinții"], "answer": 1, "why": "Mutațiile introduc variație nouă, permițând explorarea altor zone ale spațiului de căutare."},
        "related": ["complexitate", "recursivitate"],
    },
]

BY_ID = {c["id"]: c for c in CONCEPTS}

HOMEWORK_PATTERNS = [
    r"\brezolva(-mi)?\b", r"\brezolvarea\b", r"\bscrie(-mi)?\b.*\b(tot|complet|intreg)", r"\bda(-mi)?\b.*\b(solutia|codul|raspunsul)",
    r"\bfa(-mi)?\b.*\btema\b", r"\btema\b.*\b(rezolv|complet|solutie)", r"\bsolutia completa\b", r"\bcodul complet\b",
]

GREETINGS = ["salut", "buna", "hello", "hei", "hey", "neata", "servus"]


def find_concepts(question):
    q = norm(question)
    scored = []
    for c in CONCEPTS:
        score = 0
        for kw in c["keywords"]:
            k = norm(kw)
            tail = r"(?![a-z0-9])" if len(k) <= 3 else ""
            if re.search(r"(?<![a-z0-9])" + re.escape(k) + tail, q):
                score += 3 if " " in k else 2
        if norm(c["title"]) in q:
            score += 4
        if score:
            scored.append((score, c))
    scored.sort(key=lambda x: -x[0])
    return [c for _, c in scored]


def is_homework_request(question):
    q = norm(question)
    return any(re.search(p, q) for p in HOMEWORK_PATTERNS)


def render_concept(c, level):
    """Explicatie adaptata nivelului: incepator = analogie + pasi; avansat = pasi + aprofundare + capcane."""
    out = {
        "id": c["id"], "title": c["title"], "area": c["area"], "summary": c["summary"],
        "steps": c["steps"], "example": c["example"], "quiz": c["quiz"],
        "related": [{"id": r, "title": BY_ID[r]["title"]} for r in c["related"] if r in BY_ID],
    }
    if level == "beginner":
        out["analogy"] = c["analogy"]
    if level in ("intermediate", "advanced"):
        out["deeper"] = c["deeper"]
    if level == "advanced" or level == "intermediate":
        out["pitfalls"] = c["pitfalls"]
    return out


def answer(question, level="beginner"):
    """Intoarce un raspuns structurat pentru zona de cercetare."""
    q = norm(question).strip(" ?!.")
    matches = find_concepts(question)
    homework = is_homework_request(question)

    if q in GREETINGS or (len(q.split()) <= 2 and q.split() and q.split()[0] in GREETINGS):
        return {
            "kind": "greeting",
            "text": "Salut! Sunt Fulgi ❄ — te ajut să înțelegi concepte de IT pas cu pas. Întreabă-mă despre POO, "
                    "principii de proiectare, algoritmi, C/C++, rețele sau IoT, ori trimite-mi codul tău pentru verificare.",
            "suggestions": [c["title"] for c in CONCEPTS[:6]],
        }

    if homework:
        c = matches[0] if matches else None
        return {
            "kind": "guidance",
            "text": "Nu îți scriu soluția completă a temei — scopul meu e să te ajut să ajungi singur la ea. "
                    "Uite cum aș aborda problema:",
            "steps": [
                "Reformulează cerința cu cuvintele tale: ce intră (input) și ce trebuie să iasă (output)?",
                "Rezolvă de mână un exemplu mic și notează pașii pe care i-ai făcut.",
                "Transformă pașii în pseudocod, apoi în funcții mici, fiecare cu o singură responsabilitate.",
                "Scrie codul în Compilator — îți dau sugestii pe parcurs, inclusiv pentru cerințele lăsate în comentarii.",
                "Testează cu cazuri limită (listă goală, un singur element, valori negative).",
            ],
            "concept": render_concept(c, level) if c else None,
        }

    if matches:
        main = matches[0]
        return {
            "kind": "concept",
            "concept": render_concept(main, level),
            "also": [{"id": m["id"], "title": m["title"]} for m in matches[1:4]],
        }

    return {
        "kind": "unknown",
        "text": "Încă nu am o explicație pentru asta în baza mea de cunoștințe. Încearcă să reformulezi sau alege un subiect:",
        "suggestions": [c["title"] for c in CONCEPTS],
    }


def plain_text(result):
    """Varianta text a raspunsului, salvata in istoric (compatibila cu tabelul Conversatii)."""
    if result["kind"] == "concept":
        c = result["concept"]
        return c["title"] + ": " + c["summary"] + "\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(c["steps"], 1))
    if result["kind"] == "guidance":
        return result["text"] + "\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(result["steps"], 1))
    return result.get("text", "")