import random
import string
import os
import json
import threading
import tkinter as tk
from tkinter import messagebox

# MEJORA 5 — Sonidos: winsound solo está en Windows, fallback silencioso
try:
    import winsound
    SONIDO_OK = True
except ImportError:
    SONIDO_OK = False


# EXCEPCIONES PERSONALIZADAS

class LongitudInvalidaError(Exception):
    """Longitud ingresada menor al mínimo permitido por la dificultad."""
    pass

class NoNumericoError(Exception):
    """El usuario ingresó un valor que no es un entero positivo."""
    pass

class ContrasenaInvalidaError(Exception):
    """La contraseña no cumple alguno de los requisitos."""
    pass


# CLASE CONTRASEÑA — SOBRECARGA (__str__, __len__, __eq__)

class Contrasena:
    """
    Genera y valida contraseñas aleatorias.
    SOBRECARGA:
      __init__(longitud=10) → constructor con parámetro por defecto
      __str__  → str(c)    devuelve la contraseña como texto
      __len__  → len(c)    devuelve cuántos caracteres tiene
      __eq__   → c1 == c2  compara dos contraseñas
    """
    ESPECIALES = list("¿¡?=)(/¨*+-%&$#!")

    def __init__(self, longitud=10):
        self.longitud = longitud
        self.valor    = None

    def generar(self):
        mayusculas = list(string.ascii_uppercase)
        minusculas = list(string.ascii_lowercase)
        numeros    = list(string.digits)
        universo   = mayusculas + minusculas + numeros + self.ESPECIALES

        if self.longitud > len(universo):
            raise ContrasenaInvalidaError(
                f"Longitud {self.longitud} imposible: máximo {len(universo)} caracteres únicos.")

        obligatorios = [
            random.choice(mayusculas),
            random.choice(minusculas),
            random.choice(numeros),
            random.choice(self.ESPECIALES),
        ]
        universo_restante = [c for c in universo if c not in obligatorios]
        extras = random.sample(universo_restante, self.longitud - len(obligatorios))
        todos  = obligatorios + extras
        random.shuffle(todos)
        self.valor = "".join(todos)
        return self.valor

    def validar(self):
        if self.valor is None:
            raise ContrasenaInvalidaError("No se ha generado ninguna contraseña.")
        v = self.valor
        if len(v) < 8:
            raise ContrasenaInvalidaError(f"Longitud insuficiente: {len(v)} (mínimo 8).")
        if not any(c.isupper() for c in v):
            raise ContrasenaInvalidaError("Falta al menos una letra mayúscula.")
        if not any(c.islower() for c in v):
            raise ContrasenaInvalidaError("Falta al menos una letra minúscula.")
        if not any(c.isdigit() for c in v):
            raise ContrasenaInvalidaError("Falta al menos un número.")
        if not any(c in self.ESPECIALES for c in v):
            raise ContrasenaInvalidaError("Falta al menos un carácter especial.")
        if len(v) != len(set(v)):
            raise ContrasenaInvalidaError("La contraseña tiene caracteres repetidos.")
        return True

    def __str__(self):  return self.valor if self.valor else "(sin generar)"
    def __len__(self):  return len(self.valor) if self.valor else 0
    def __eq__(self, other):
        return isinstance(other, Contrasena) and self.valor == other.valor


# CLASE BASE COFRE — HERENCIA + POLIMORFISMO

class Cofre:
    """
    Clase BASE. No se instancia directamente.
    HERENCIA:    CofreComun, CofreRaro, CofreLegendario, CofreMaldito heredan de aquí.
    POLIMORFISMO: abrir() es redefinido por cada subclase.
    SOBRECARGA:  __str__ da representación legible.
    """
    def __init__(self, tipo, puntos, emoji, color):
        self.tipo = tipo; self.puntos = puntos
        self.emoji = emoji; self.color = color

    def abrir(self):
        raise NotImplementedError("Cada tipo de cofre debe implementar abrir().")

    def __str__(self):
        s = "+" if self.puntos >= 0 else ""
        return f"{self.emoji} Cofre {self.tipo} ({s}{self.puntos} pts)"


class CofreComun(Cofre):
    """HERENCIA + POLIMORFISMO."""
    def __init__(self): super().__init__("Común", 10, "📦", "#a8c7fa")
    def abrir(self): return "Un cofre común... pequeño botín, pero suma."

class CofreRaro(Cofre):
    """HERENCIA + POLIMORFISMO."""
    def __init__(self): super().__init__("Raro", 25, "💎", "#c39bd3")
    def abrir(self): return "¡Cofre raro! La suerte está de tu lado."

class CofreLegendario(Cofre):
    """HERENCIA + POLIMORFISMO."""
    def __init__(self): super().__init__("Legendario", 50, "🏆", "#ffd700")
    def abrir(self): return "¡¡LEGENDARIO!! ¡Contraseña perfecta, cazador imparable!"

class CofreMaldito(Cofre):
    """HERENCIA + POLIMORFISMO."""
    def __init__(self, penalizacion=-20):
        super().__init__("Maldito", penalizacion, "💀", "#ff6b6b")
    def abrir(self): return "El cofre maldito te consume energía. ¡Cuidado!"


def cofre_aleatorio(pesos=(60, 30, 10)):
    """POLIMORFISMO: devuelve una subclase distinta en cada llamada."""
    return random.choices([CofreComun, CofreRaro, CofreLegendario], weights=pesos, k=1)[0]()


# CONSTANTES DE CONFIGURACIÓN

TEMAS = {
    "oscuro": {
        "BG": "#0f0f23", "PANEL": "#16213e", "PANEL2": "#1a1a3e",
        "ACCENT": "#6c63ff", "TEXT": "#e0e0ff", "SUBTEXT": "#7777aa",
        "SUCCESS": "#00d4aa", "ERROR": "#ff6b6b", "GOLD": "#ffd700",
        "ENTRY_BG": "#0d0d2b", "LOG_BG": "#090916",
        "TOGGLE_TXT": "☀️  Modo claro",
    },
    "claro": {
        "BG": "#f2f2f8", "PANEL": "#e0e0ee", "PANEL2": "#e8e8f4",
        "ACCENT": "#5a52e0", "TEXT": "#1a1a3e", "SUBTEXT": "#555577",
        "SUCCESS": "#007a5e", "ERROR": "#cc2222", "GOLD": "#886600",
        "ENTRY_BG": "#ffffff", "LOG_BG": "#ebebf5",
        "TOGGLE_TXT": "🌙  Modo oscuro",
    },
}

# MEJORA 16 — Configuración de dificultades
DIFICULTADES = {
    "Fácil":  {"pesos": [70,25,5],  "penalizacion": -10, "min_long": 8,
               "emoji": "🌱", "color": "#00d4aa",
               "desc": "Penalización baja.\nMínimo 8 caracteres."},
    "Normal": {"pesos": [60,30,10], "penalizacion": -20, "min_long": 8,
               "emoji": "⚔️", "color": "#6c63ff",
               "desc": "Modo estándar.\nMínimo 8 caracteres."},
    "Difícil":{"pesos": [50,30,20], "penalizacion": -30, "min_long": 10,
               "emoji": "💀", "color": "#ff6b6b",
               "desc": "Mayor penalización.\nMínimo 10 caracteres."},
}

# MEJORA 9 — Tabla de niveles según puntaje
NIVELES = [
    (300, "Legendario", "👑", "#ffd700"),
    (150, "Maestro",    "🔮", "#c39bd3"),
    (50,  "Cazador",    "⚔️", "#a8c7fa"),
    (0,   "Aprendiz",   "🌱", "#7777aa"),
]

# MEJORA 19 — Definición de logros
LOGROS_DEF = {
    "primer_cofre":      {"nombre": "Primera apertura",  "desc": "Abre tu primer cofre válido",       "emoji": "🎯"},
    "primer_legendario": {"nombre": "¡Leyenda!",         "desc": "Abre un cofre Legendario",           "emoji": "🏆"},
    "racha_5":           {"nombre": "En racha",          "desc": "5 contraseñas válidas seguidas",     "emoji": "🔥"},
    "racha_10":          {"nombre": "Imparable",         "desc": "10 válidas seguidas",                "emoji": "⚡"},
    "puntos_100":        {"nombre": "Centenario",        "desc": "Acumula 100 puntos",                 "emoji": "💯"},
    "puntos_500":        {"nombre": "Gran maestro",      "desc": "Acumula 500 puntos",                 "emoji": "👑"},
    "longitud_20":       {"nombre": "Maximista",         "desc": "Contraseña de 20+ caracteres",      "emoji": "📏"},
    "sin_maldicion_10":  {"nombre": "Pureza total",      "desc": "10 rondas seguidas sin maldición",  "emoji": "✨"},
    "modo_dificil":      {"nombre": "Temerario",         "desc": "Juega en modo Difícil",              "emoji": "💀"},
}
LOGROS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logros_cazador.json")


# INTERFAZ GRÁFICA

class CazadorApp:
    """
    Interfaz gráfica completa con las mejoras 1–9, 12, 15, 16 y 19.
    """

    def __init__(self, root):
        self.root = root
        self.root.title("🗡️ Cazador de Contraseñas")

        # Tamaño responsivo
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        w = max(600, min(700, int(sw * 0.44)))
        h = max(720, min(940, int(sh * 0.93)))
        root.geometry(f"{w}x{h}+{(sw-w)//2}+{max(0,(sh-h)//2)}")
        root.minsize(580, 700)
        root.resizable(True, True)

        # Estado del juego
        self.puntaje              = 0
        self.ronda                = 0
        self.racha                = 0
        self.racha_max            = 0
        self.rondas_sin_maldicion = 0
        self.tema_actual          = "oscuro"
        self._contrasena_actual   = None
        self._animando            = False
        self._anim_cofre          = None
        self._anim_valido         = True
        self._anim_error_msg      = ""
        self.dif_nombre           = "Normal"
        self.dif_config           = DIFICULTADES["Normal"]
        self._refs_tema           = []

        # MEJORA 19 — Cargar logros persistentes
        self.logros_desbloqueados = self._cargar_logros()

        self._construir_splash()  # MEJORA 16

    def _t(self, k): return TEMAS[self.tema_actual][k]

    def _w(self, cls, parent, tema_map, **kw):
        """Crea widget con colores del tema activo y lo registra para actualizaciones."""
        colores = {opt: self._t(key) for opt, key in tema_map.items()}
        w = cls(parent, **kw, **colores)
        self._refs_tema.append((w, tema_map))
        return w

    # MEJORA 19 — Persistencia de logros

    def _cargar_logros(self):
        try:
            with open(LOGROS_FILE, "r", encoding="utf-8") as f:
                return set(json.load(f).get("desbloqueados", []))
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return set()

    def _guardar_logros(self):
        try:
            with open(LOGROS_FILE, "w", encoding="utf-8") as f:
                json.dump({"desbloqueados": list(self.logros_desbloqueados)}, f, indent=2)
        except OSError:
            pass

    # MEJORA 16 — Splash screen con selección de dificultad

    def _construir_splash(self):
        """Pantalla de bienvenida con 3 tarjetas de dificultad."""
        self.root.configure(bg=self._t("BG"))
        self._refs_tema.append((self.root, {"bg": "BG"}))

        self.frm_splash = self._w(tk.Frame, self.root, {"bg": "BG"})
        self.frm_splash.pack(fill="both", expand=True)

        self._w(tk.Frame, self.frm_splash, {"bg": "BG"}, height=50).pack()

        self._w(tk.Label, self.frm_splash, {"bg": "BG", "fg": "GOLD"},
            text="🗡️  CAZADOR DE CONTRASEÑAS",
            font=("Segoe UI", 22, "bold")).pack()

        self._w(tk.Label, self.frm_splash, {"bg": "BG", "fg": "SUBTEXT"},
            text="Genera contraseñas · Abre cofres · Acumula puntos",
            font=("Segoe UI", 11)).pack(pady=(6, 0))

        self._w(tk.Label, self.frm_splash, {"bg": "BG", "fg": "TEXT"},
            text="Elige tu dificultad", font=("Segoe UI", 13, "bold")).pack(pady=(44, 16))

        frm_cards = self._w(tk.Frame, self.frm_splash, {"bg": "BG"})
        frm_cards.pack()

        for nombre, cfg in DIFICULTADES.items():
            self._crear_carta_dif(frm_cards, nombre, cfg)

        self._w(tk.Frame, self.frm_splash, {"bg": "BG"}).pack(expand=True)

    def _crear_carta_dif(self, parent, nombre, cfg):
        """Crea una tarjeta de dificultad en el splash."""
        carta = self._w(tk.Frame, parent, {"bg": "PANEL2"})
        carta.pack(side="left", padx=14, ipadx=12, ipady=14)

        self._w(tk.Label, carta, {"bg": "PANEL2"},
            text=cfg["emoji"], font=("Segoe UI", 30)).pack(pady=(10, 0))

        self._w(tk.Label, carta, {"bg": "PANEL2", "fg": "TEXT"},
            text=nombre, font=("Segoe UI", 13, "bold")).pack(pady=(4, 0))

        self._w(tk.Label, carta, {"bg": "PANEL2", "fg": "SUBTEXT"},
            text=cfg["desc"], font=("Segoe UI", 9),
            justify="center", wraplength=130).pack(pady=(6, 0))

        self._w(tk.Label, carta, {"bg": "PANEL2", "fg": "SUBTEXT"},
            text=f"Mín. {cfg['min_long']} chars  ·  {cfg['penalizacion']} pts",
            font=("Segoe UI", 8)).pack(pady=(4, 10))

        btn = tk.Button(carta, text="Jugar →",
            font=("Segoe UI", 10, "bold"),
            bg=cfg["color"], fg="#0f0f23",
            relief="flat", bd=0, cursor="hand2", padx=18, pady=8,
            command=lambda n=nombre: self._iniciar_juego(n))
        btn.pack(pady=(0, 10))

    def _iniciar_juego(self, dificultad):
        """Transición del splash a la pantalla de juego."""
        self.dif_nombre = dificultad
        self.dif_config = DIFICULTADES[dificultad]
        self.frm_splash.destroy()
        self._refs_tema = []
        self._construir_ui()

        if dificultad == "Difícil":
            self._desbloquear_logro("modo_dificil")

    # PANTALLA DE JUEGO

    def _construir_ui(self):
        """Construye la interfaz principal del juego."""
        self.root.configure(bg=self._t("BG"))
        self._refs_tema.append((self.root, {"bg": "BG"}))

        # ENCABEZADO
        frm_h = self._w(tk.Frame, self.root, {"bg": "BG"})
        frm_h.pack(fill="x", pady=(18, 0))

        self._w(tk.Label, frm_h, {"bg": "BG", "fg": "GOLD"},
            text="🗡️  CAZADOR DE CONTRASEÑAS",
            font=("Segoe UI", 19, "bold")).pack()

        dif_color = self.dif_config["color"]
        self._w(tk.Label, frm_h, {"bg": "BG", "fg": "SUBTEXT"},
            text=f"Dificultad: {self.dif_config['emoji']} {self.dif_nombre}  ·  "
                 f"Mín. {self.dif_config['min_long']} chars  ·  "
                 f"Penaliz. {self.dif_config['penalizacion']} pts",
            font=("Segoe UI", 9)).pack(pady=(3, 0))

        frm_hbtn = self._w(tk.Frame, frm_h, {"bg": "BG"})
        frm_hbtn.pack(pady=(6, 0))

        self.btn_toggle = self._w(tk.Button, frm_hbtn,
            {"bg": "BG", "fg": "SUBTEXT", "activebackground": "BG", "activeforeground": "TEXT"},
            text=self._t("TOGGLE_TXT"), font=("Segoe UI", 9),
            relief="flat", bd=0, cursor="hand2", padx=8,
            command=self._toggle_tema)
        self.btn_toggle.pack(side="left", padx=6)

        # MEJORA 19 — botón de logros
        self._w(tk.Button, frm_hbtn,
            {"bg": "BG", "fg": "SUBTEXT", "activebackground": "BG", "activeforeground": "GOLD"},
            text="🏅 Logros", font=("Segoe UI", 9),
            relief="flat", bd=0, cursor="hand2", padx=8,
            command=self._abrir_panel_logros).pack(side="left", padx=6)

        # SEPARADOR
        self._w(tk.Frame, self.root, {"bg": "ACCENT"}, height=2).pack(
            fill="x", padx=22, pady=(10, 0))

        # STATS — puntaje | ronda | racha
        frm_s = self._w(tk.Frame, self.root, {"bg": "PANEL"})
        frm_s.pack(fill="x", padx=22)

        col_pts = self._w(tk.Frame, frm_s, {"bg": "PANEL"})
        col_pts.pack(side="left", expand=True, pady=12)
        self._w(tk.Label, col_pts, {"bg": "PANEL", "fg": "SUBTEXT"},
            text="PUNTAJE", font=("Segoe UI", 9, "bold")).pack()
        self.lbl_puntaje = self._w(tk.Label, col_pts, {"bg": "PANEL", "fg": "GOLD"},
            text="0 pts", font=("Segoe UI", 19, "bold"))
        self.lbl_puntaje.pack()
        # MEJORA 9 — nivel bajo el puntaje
        self.lbl_nivel = self._w(tk.Label, col_pts, {"bg": "PANEL", "fg": "SUBTEXT"},
            text="🌱 Aprendiz", font=("Segoe UI", 9, "bold"))
        self.lbl_nivel.pack(pady=(2, 0))

        self._w(tk.Frame, frm_s, {"bg": "ACCENT"}, width=2).pack(side="left", fill="y", padx=10)

        col_rnd = self._w(tk.Frame, frm_s, {"bg": "PANEL"})
        col_rnd.pack(side="left", expand=True, pady=12)
        self._w(tk.Label, col_rnd, {"bg": "PANEL", "fg": "SUBTEXT"},
            text="RONDA", font=("Segoe UI", 9, "bold")).pack()
        self.lbl_ronda = self._w(tk.Label, col_rnd, {"bg": "PANEL", "fg": "GOLD"},
            text="—", font=("Segoe UI", 19, "bold"))
        self.lbl_ronda.pack()

        self._w(tk.Frame, frm_s, {"bg": "ACCENT"}, width=2).pack(side="left", fill="y", padx=10)

        col_racha = self._w(tk.Frame, frm_s, {"bg": "PANEL"})
        col_racha.pack(side="left", expand=True, pady=12)
        self._w(tk.Label, col_racha, {"bg": "PANEL", "fg": "SUBTEXT"},
            text="RACHA 🔥", font=("Segoe UI", 9, "bold")).pack()
        self.lbl_racha = self._w(tk.Label, col_racha, {"bg": "PANEL", "fg": "GOLD"},
            text="0", font=("Segoe UI", 19, "bold"))
        self.lbl_racha.pack()
        self.lbl_racha_max = self._w(tk.Label, col_racha, {"bg": "PANEL", "fg": "SUBTEXT"},
            text="máx: 0", font=("Segoe UI", 8))
        self.lbl_racha_max.pack()

        # INPUT longitud
        frm_inp = self._w(tk.Frame, self.root, {"bg": "BG"})
        frm_inp.pack(fill="x", padx=22, pady=(12, 6))

        self._w(tk.Label, frm_inp, {"bg": "BG", "fg": "TEXT"},
            text=f"Longitud de la contraseña  (mínimo {self.dif_config['min_long']} caracteres)",
            font=("Segoe UI", 10)).pack(anchor="w")

        frm_er = self._w(tk.Frame, frm_inp, {"bg": "BG"})
        frm_er.pack(anchor="w", pady=(5, 0))

        self.entry = self._w(tk.Entry, frm_er,
            {"bg": "ENTRY_BG", "fg": "GOLD", "insertbackground": "TEXT"},
            font=("Courier New", 17, "bold"), relief="flat", bd=0,
            width=6, justify="center")
        self.entry.pack(side="left")
        self.entry.insert(0, str(self.dif_config["min_long"]))
        self.entry.bind("<Return>", lambda e: self._jugar_ronda())

        self._w(tk.Label, frm_er, {"bg": "BG", "fg": "SUBTEXT"},
            text=" caracteres", font=("Segoe UI", 10)).pack(side="left")

        # BOTÓN GENERAR
        self.btn_generar = self._w(tk.Button, self.root,
            {"bg": "ACCENT", "fg": "TEXT", "activebackground": "ACCENT", "activeforeground": "TEXT"},
            text="⚔️   GENERAR CONTRASEÑA",
            font=("Segoe UI", 12, "bold"), relief="flat", bd=0,
            cursor="hand2", padx=22, pady=9, command=self._jugar_ronda)
        self.btn_generar.pack(pady=(8, 12))

        # PANEL — contraseña generada
        frm_pw = self._w(tk.Frame, self.root, {"bg": "PANEL2"})
        frm_pw.pack(fill="x", padx=22, pady=(0, 7))

        self._w(tk.Label, frm_pw, {"bg": "PANEL2", "fg": "SUBTEXT"},
            text="CONTRASEÑA GENERADA", font=("Segoe UI", 8, "bold"),
            pady=5).pack(anchor="w", padx=14)

        frm_pwr = self._w(tk.Frame, frm_pw, {"bg": "PANEL2"})
        frm_pwr.pack(fill="x", padx=14, pady=(0, 4))

        self.lbl_pw = self._w(tk.Label, frm_pwr, {"bg": "PANEL2", "fg": "SUBTEXT"},
            text="— — —", font=("Courier New", 19, "bold"), pady=6)
        self.lbl_pw.pack(side="left", expand=True)

        self.btn_copiar = self._w(tk.Button, frm_pwr,
            {"bg": "PANEL", "fg": "SUBTEXT", "activebackground": "PANEL", "activeforeground": "TEXT"},
            text="📋 Copiar", font=("Segoe UI", 9),
            relief="flat", bd=0, cursor="hand2", padx=10, pady=5,
            command=self._copiar_contrasena)
        self.btn_copiar.pack(side="right")

        # MEJORA 12 — Desglose coloreado de caracteres
        self._w(tk.Label, frm_pw, {"bg": "PANEL2", "fg": "SUBTEXT"},
            text="Desglose:", font=("Segoe UI", 8)).pack(anchor="w", padx=14)

        self.txt_desglose = self._w(tk.Text, frm_pw, {"bg": "PANEL2"},
            height=1, relief="flat", bd=0, state="disabled",
            font=("Courier New", 13, "bold"), cursor="arrow", padx=14)
        self.txt_desglose.pack(fill="x", pady=(0, 2))
        self.txt_desglose.tag_configure("may", foreground="#ffd700")
        self.txt_desglose.tag_configure("min", foreground="#a8c7fa")
        self.txt_desglose.tag_configure("num", foreground="#00d4aa")
        self.txt_desglose.tag_configure("esp", foreground="#c39bd3")

        # MEJORA 3 — Barra de fuerza
        frm_f = self._w(tk.Frame, frm_pw, {"bg": "PANEL2"})
        frm_f.pack(fill="x", padx=14, pady=(2, 10))

        self._w(tk.Label, frm_f, {"bg": "PANEL2", "fg": "SUBTEXT"},
            text="Fuerza:", font=("Segoe UI", 8)).pack(side="left")

        self.canvas_fuerza = self._w(tk.Canvas, frm_f, {"bg": "PANEL2"},
            width=240, height=11, highlightthickness=0)
        self.canvas_fuerza.pack(side="left", padx=(7, 0))

        self.lbl_fuerza = self._w(tk.Label, frm_f, {"bg": "PANEL2", "fg": "SUBTEXT"},
            text="—", font=("Segoe UI", 8, "bold"))
        self.lbl_fuerza.pack(side="left", padx=(7, 0))

        self._dibujar_barra_fuerza(None, None)

        # PANEL — cofre obtenido
        frm_c = self._w(tk.Frame, self.root, {"bg": "PANEL2"})
        frm_c.pack(fill="x", padx=22, pady=(0, 7))

        self._w(tk.Label, frm_c, {"bg": "PANEL2", "fg": "SUBTEXT"},
            text="COFRE OBTENIDO", font=("Segoe UI", 8, "bold"),
            pady=5).pack(anchor="w", padx=14)

        self.lbl_cofre = self._w(tk.Label, frm_c, {"bg": "PANEL2", "fg": "SUBTEXT"},
            text="Pulsa el botón para comenzar...",
            font=("Segoe UI", 14, "bold"), pady=5)
        self.lbl_cofre.pack()

        self.lbl_detalle = self._w(tk.Label, frm_c, {"bg": "PANEL2", "fg": "SUBTEXT"},
            text="", font=("Segoe UI", 9),
            wraplength=520, justify="center", pady=3)
        self.lbl_detalle.pack()

        # HISTORIAL
        frm_lw = self._w(tk.Frame, self.root, {"bg": "BG"})
        frm_lw.pack(fill="both", expand=True, padx=22, pady=(0, 6))

        self._w(tk.Label, frm_lw, {"bg": "BG", "fg": "SUBTEXT"},
            text="HISTORIAL DE RONDAS", font=("Segoe UI", 8, "bold")).pack(
            anchor="w", pady=(0, 3))

        frm_log = self._w(tk.Frame, frm_lw, {"bg": "LOG_BG"})
        frm_log.pack(fill="both", expand=True)

        self.log = self._w(tk.Text, frm_log, {"bg": "LOG_BG", "fg": "TEXT"},
            font=("Segoe UI", 9), relief="flat", bd=0,
            state="disabled", wrap="word")
        self.log.pack(side="left", fill="both", expand=True)
        self.log.tag_configure("ok",    foreground="#00d4aa")
        self.log.tag_configure("error", foreground="#ff6b6b")

        sb = self._w(tk.Scrollbar, frm_log,
            {"bg": "PANEL", "troughcolor": "BG"},
            command=self.log.yview, relief="flat")
        sb.pack(side="right", fill="y")
        self.log.config(yscrollcommand=sb.set)

        # BOTÓN SALIR
        self._w(tk.Button, self.root,
            {"bg": "PANEL", "fg": "SUBTEXT",
             "activebackground": "ERROR", "activeforeground": "TEXT"},
            text="Salir del juego", font=("Segoe UI", 10),
            relief="flat", bd=0, cursor="hand2", padx=14, pady=6,
            command=self._salir).pack(pady=(0, 12))

    # TEMA

    def _aplicar_tema(self):
        self.btn_toggle.configure(text=self._t("TOGGLE_TXT"))
        for widget, tema_map in self._refs_tema:
            cfg = {opt: self._t(key) for opt, key in tema_map.items()}
            try: widget.configure(**cfg)
            except tk.TclError: pass
        self._dibujar_barra_fuerza(
            len(self._contrasena_actual) if self._contrasena_actual else None, None)

    def _toggle_tema(self):
        self.tema_actual = "claro" if self.tema_actual == "oscuro" else "oscuro"
        self._aplicar_tema()

    # MEJORA 1 — Copiar al portapapeles

    def _copiar_contrasena(self):
        if not self._contrasena_actual: return
        self.root.clipboard_clear()
        self.root.clipboard_append(str(self._contrasena_actual))
        self.root.update()
        self.btn_copiar.configure(text="✅ ¡Copiado!")
        self.root.after(1500, lambda: self.btn_copiar.configure(text="📋 Copiar"))

    # MEJORA 3 — Barra de fuerza

    def _calcular_fuerza(self, longitud):
        if longitud <= 9:  return 18,  "#ff6b6b", "Débil"
        if longitud <= 11: return 40,  "#ffa040", "Regular"
        if longitud <= 14: return 62,  "#ffd700", "Buena"
        if longitud <= 17: return 82,  "#90ee90", "Fuerte"
        return 100, "#00d4aa", "Muy fuerte"

    def _dibujar_barra_fuerza(self, longitud, etiqueta=None):
        bg = self._t("PANEL")
        self.canvas_fuerza.configure(bg=self._t("PANEL2"))
        self.canvas_fuerza.delete("all")
        self.canvas_fuerza.create_rectangle(0, 0, 240, 11, fill=bg, outline="")
        if longitud:
            pct, color, nivel = self._calcular_fuerza(longitud)
            ancho = int(240 * pct / 100)
            if ancho: self.canvas_fuerza.create_rectangle(0, 0, ancho, 11, fill=color, outline="")
            self.lbl_fuerza.configure(text=etiqueta or nivel, fg=color)
        else:
            self.lbl_fuerza.configure(text="—", fg=self._t("SUBTEXT"))

    # MEJORA 9 — Sistema de niveles

    def _actualizar_nivel(self):
        for umbral, nombre, emoji, color in NIVELES:
            if self.puntaje >= umbral:
                self.lbl_nivel.configure(text=f"{emoji} {nombre}", fg=color)
                break

    # MEJORA 12 — Desglose coloreado

    def _mostrar_desglose(self, contrasena):
        self.txt_desglose.configure(state="normal")
        self.txt_desglose.delete("1.0", "end")
        if contrasena and contrasena.valor:
            for ch in contrasena.valor:
                tag = ("may" if ch.isupper() else
                       "num" if ch.isdigit() else
                       "esp" if ch in Contrasena.ESPECIALES else "min")
                self.txt_desglose.insert("end", ch + " ", tag)
        self.txt_desglose.configure(state="disabled")

    # MEJORA 5 — Sonidos

    def _reproducir_sonido(self, tipo_cofre):
        if not SONIDO_OK: return
        def _play():
            try:
                if tipo_cofre == "Legendario":
                    for f in [523, 659, 784, 1047]: winsound.Beep(f, 110)
                elif tipo_cofre == "Raro":
                    winsound.Beep(523, 150); winsound.Beep(659, 200)
                elif tipo_cofre == "Común":
                    winsound.Beep(440, 200)
                else:
                    winsound.Beep(220, 350)
            except Exception: pass
        threading.Thread(target=_play, daemon=True).start()

    # LÓGICA DE RONDA (con animaciones)

    def _jugar_ronda(self):
        if self._animando: return
        self._animando = True
        self.btn_generar.configure(state="disabled")

        self.ronda += 1
        self.lbl_ronda.configure(text=str(self.ronda))

        entrada = self.entry.get().strip()

        try:
            if not entrada.isdigit():
                raise NoNumericoError(f"'{entrada}' no es un número válido.")

            longitud = int(entrada)
            min_l    = self.dif_config["min_long"]
            if longitud < min_l:
                raise LongitudInvalidaError(
                    f"En modo {self.dif_nombre} el mínimo es {min_l}. Ingresaste: {longitud}.")

            contrasena = Contrasena(longitud)
            contrasena.generar()
            contrasena.validar()

            # Resultado guardado antes de animar
            self._contrasena_actual = contrasena
            cofre = cofre_aleatorio(self.dif_config["pesos"])
            self.puntaje  += cofre.puntos
            self.racha    += 1
            self.racha_max = max(self.racha, self.racha_max)
            self.rondas_sin_maldicion += 1
            self._anim_cofre  = cofre
            self._anim_valido = True

            # MEJORA 15 — Typewriter
            self.lbl_pw.configure(fg=self._t("SUCCESS"))
            self._animar_typewriter(str(contrasena), 0)

        except (NoNumericoError, LongitudInvalidaError, ContrasenaInvalidaError) as e:
            pen = self.dif_config["penalizacion"]
            self.puntaje += pen
            self.racha    = 0
            self.rondas_sin_maldicion = 0
            self._contrasena_actual = None
            self._anim_cofre  = CofreMaldito(pen)
            self._anim_valido = False
            self._anim_error_msg = str(e)

            self.lbl_pw.configure(text="❌  ERROR", fg=self._t("ERROR"))
            self._mostrar_desglose(None)
            self._dibujar_barra_fuerza(None)

            # MEJORA 8 — animación cofre maldito
            frames = ["❓  ...", "💀  ¡Maldición!"]
            self.root.after(120, lambda: self._animar_cofre(frames, 0))

    # MEJORA 15 — Typewriter carácter por carácter

    def _animar_typewriter(self, texto, idx):
        if idx < len(texto):
            self.lbl_pw.configure(text=texto[:idx+1] + "▌")
            self.root.after(38, lambda: self._animar_typewriter(texto, idx+1))
        else:
            self.lbl_pw.configure(text=texto)
            self._mostrar_desglose(self._contrasena_actual)
            # MEJORA 3 — barra de fuerza después del typewriter
            pct, color, nivel = self._calcular_fuerza(len(self._contrasena_actual))
            self._dibujar_barra_fuerza(len(self._contrasena_actual), nivel)
            # MEJORA 8 — animación del cofre
            frames = ["❓  Abriendo...", "🔒  ...", "🔓  ¡Ya casi!", "✨  ¡Premio!"]
            self.root.after(180, lambda: self._animar_cofre(frames, 0))

    # MEJORA 8 — Animación de apertura del cofre

    def _animar_cofre(self, frames, idx):
        if idx < len(frames):
            self.lbl_cofre.configure(text=frames[idx], fg=self._t("SUBTEXT"))
            self.root.after(210, lambda: self._animar_cofre(frames, idx+1))
        else:
            if self._anim_valido:
                self._finalizar_ronda_valida()
            else:
                self._finalizar_ronda_error()
            self._animando = False
            self.btn_generar.configure(state="normal")

    def _finalizar_ronda_valida(self):
        cofre = self._anim_cofre
        signo = f"+{cofre.puntos}"

        self.lbl_cofre.configure(
            text=f"{cofre.emoji}  Cofre {cofre.tipo}  ({signo} pts)",
            fg=cofre.color)
        self.lbl_detalle.configure(
            text=f"✅  {cofre.abrir()}", fg=self._t("SUCCESS"))

        self.lbl_puntaje.configure(text=f"{self.puntaje} pts")
        self.lbl_racha.configure(text=str(self.racha))
        self.lbl_racha_max.configure(text=f"máx: {self.racha_max}")
        self._actualizar_nivel()

        self._reproducir_sonido(cofre.tipo)
        self._agregar_log(
            f"Ronda {self.ronda}: {str(self._contrasena_actual)}  "
            f"({len(self._contrasena_actual)} chars)  →  "
            f"{cofre.emoji} {cofre.tipo} ({signo} pts)", "ok")
        self._verificar_logros(self._contrasena_actual, cofre)

    def _finalizar_ronda_error(self):
        cofre = self._anim_cofre
        self.lbl_cofre.configure(
            text=f"💀  Cofre Maldito  ({self.dif_config['penalizacion']} pts)",
            fg=self._t("ERROR"))
        self.lbl_detalle.configure(
            text=f"❌  {cofre.abrir()}  —  {self._anim_error_msg}",
            fg=self._t("ERROR"))

        self.lbl_puntaje.configure(text=f"{self.puntaje} pts")
        self.lbl_racha.configure(text="0")
        self._actualizar_nivel()

        self._reproducir_sonido("Maldito")
        self._agregar_log(
            f"Ronda {self.ronda}: ERROR  →  💀 Maldito "
            f"({self.dif_config['penalizacion']} pts) | {self._anim_error_msg}", "error")
        self._verificar_logros(None, cofre)

    def _agregar_log(self, texto, tag="ok"):
        self.log.configure(state="normal")
        self.log.insert("end", texto + "\n", tag)
        self.log.see("end")
        self.log.configure(state="disabled")

    # MEJORA 19 — Sistema de logros

    def _verificar_logros(self, contrasena, cofre):
        nuevos = []
        def chk(logro_id, condicion):
            if condicion and logro_id not in self.logros_desbloqueados:
                nuevos.append(logro_id)

        chk("primer_cofre",      cofre.tipo != "Maldito")
        chk("primer_legendario", cofre.tipo == "Legendario")
        chk("racha_5",           self.racha >= 5)
        chk("racha_10",          self.racha >= 10)
        chk("puntos_100",        self.puntaje >= 100)
        chk("puntos_500",        self.puntaje >= 500)
        chk("longitud_20",       contrasena is not None and len(contrasena) >= 20)
        chk("sin_maldicion_10",  self.rondas_sin_maldicion >= 10)

        for i, lid in enumerate(nuevos):
            self.root.after(600 + i * 3600, lambda l=lid: self._desbloquear_logro(l))

    def _desbloquear_logro(self, logro_id):
        if logro_id in self.logros_desbloqueados: return
        self.logros_desbloqueados.add(logro_id)
        self._guardar_logros()
        self._notificar_logro(logro_id)

    def _notificar_logro(self, logro_id):
        info = LOGROS_DEF[logro_id]
        notif = tk.Toplevel(self.root)
        notif.overrideredirect(True)
        notif.attributes("-topmost", True)
        x = self.root.winfo_x() + 16
        y = self.root.winfo_y() + self.root.winfo_height() - 64
        notif.geometry(f"340x52+{x}+{y}")
        notif.configure(bg="#ffd700")
        tk.Label(notif,
            text=f"🏅  {info['emoji']} {info['nombre']}  —  {info['desc']}",
            bg="#ffd700", fg="#0f0f23",
            font=("Segoe UI", 9, "bold"), padx=12, pady=14).pack(fill="both", expand=True)
        self.root.after(3200, lambda: notif.destroy() if notif.winfo_exists() else None)

    def _abrir_panel_logros(self):
        """Ventana con todos los logros, bloqueados y desbloqueados."""
        panel = tk.Toplevel(self.root)
        panel.title("🏅 Mis Logros")
        panel.configure(bg=self._t("BG"))
        panel.geometry("370x440")
        panel.resizable(False, True)

        tk.Label(panel, text="🏅  MIS LOGROS",
            bg=self._t("BG"), fg=self._t("GOLD"),
            font=("Segoe UI", 13, "bold")).pack(pady=(18, 12))

        desbloqueados = sum(1 for l in LOGROS_DEF if l in self.logros_desbloqueados)
        tk.Label(panel, text=f"{desbloqueados} / {len(LOGROS_DEF)} desbloqueados",
            bg=self._t("BG"), fg=self._t("SUBTEXT"),
            font=("Segoe UI", 9)).pack(pady=(0, 10))

        canvas = tk.Canvas(panel, bg=self._t("BG"), highlightthickness=0)
        sb     = tk.Scrollbar(panel, command=canvas.yview, relief="flat",
                              bg=self._t("PANEL"), troughcolor=self._t("BG"))
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        canvas.pack(fill="both", expand=True, padx=12)

        frm = tk.Frame(canvas, bg=self._t("BG"))
        canvas.create_window((0, 0), window=frm, anchor="nw")

        for lid, info in LOGROS_DEF.items():
            ok    = lid in self.logros_desbloqueados
            cbg   = self._t("PANEL2") if ok else self._t("PANEL")
            cfg   = self._t("TEXT")   if ok else self._t("SUBTEXT")

            fila = tk.Frame(frm, bg=cbg)
            fila.pack(fill="x", pady=3, ipady=6)

            tk.Label(fila, text=info["emoji"] if ok else "🔒",
                bg=cbg, fg=cfg, font=("Segoe UI", 18)).pack(side="left", padx=(12, 8))

            sub = tk.Frame(fila, bg=cbg)
            sub.pack(side="left")
            tk.Label(sub, text=info["nombre"], bg=cbg, fg=cfg,
                font=("Segoe UI", 10, "bold")).pack(anchor="w")
            tk.Label(sub, text=info["desc"], bg=cbg, fg=self._t("SUBTEXT"),
                font=("Segoe UI", 8)).pack(anchor="w")

        frm.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))

    # CIERRE

    def _salir(self):
        if self.ronda == 0:
            self.root.destroy(); return

        if self.puntaje >= 300:  rango = "👑 ¡Leyenda absoluta!"
        elif self.puntaje >= 150: rango = "🔮 ¡Maestro Cazador!"
        elif self.puntaje >= 50:  rango = "⚔️ ¡Buen Cazador!"
        elif self.puntaje >= 0:   rango = "🌱 Aprendiz. ¡Sigue entrenando!"
        else:                     rango = "💀 Las maldiciones te vencieron..."

        logros_c = sum(1 for l in LOGROS_DEF if l in self.logros_desbloqueados)
        messagebox.showinfo("🏁 Fin del juego",
            f"Dificultad      : {self.dif_config['emoji']} {self.dif_nombre}\n"
            f"Rondas jugadas  : {self.ronda}\n"
            f"Puntaje final   : {self.puntaje} pts\n"
            f"Racha máxima    : {self.racha_max} seguidas\n"
            f"Logros obtenidos: {logros_c} / {len(LOGROS_DEF)}\n\n"
            f"{rango}")
        self.root.destroy()


# PUNTO DE ENTRADA

if __name__ == "__main__":
    root = tk.Tk()
    app  = CazadorApp(root)
    root.mainloop()