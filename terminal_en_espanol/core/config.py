"""
Configuración central de la Terminal Pro.
"""

import os
import json

# ── Versión ────────────────────────────────────────────────────────────────────
VERSION = "2.0.0"
APP_NAME = "Terminal Pro en Español"

# ── Rutas de datos ─────────────────────────────────────────────────────────────
DATA_DIR   = os.path.join(os.path.expanduser("~"), ".terminal_pro")
HIST_FILE  = os.path.join(DATA_DIR, "historial.json")
ALIAS_FILE = os.path.join(DATA_DIR, "aliases.json")
PREF_FILE  = os.path.join(DATA_DIR, "preferencias.json")

os.makedirs(DATA_DIR, exist_ok=True)

# ── Temas ──────────────────────────────────────────────────────────────────────
TEMAS = {
    "oscuro": {
        "bg": "#0d0d0d",
        "fg": "#e0e0e0",
        "prompt": "#00ff99",
        "error": "#ff4444",
        "info": "#4fc3f7",
        "warn": "#ffb300",
        "exito": "#69f0ae",
        "cursor": "#00ff99",
        "seleccion": "#1a3a2a",
    },
    "matrix": {
        "bg": "#000000",
        "fg": "#00ff00",
        "prompt": "#00cc00",
        "error": "#ff0000",
        "info": "#00ffff",
        "warn": "#ffff00",
        "exito": "#00ff88",
        "cursor": "#00ff00",
        "seleccion": "#002200",
    },
    "retro": {
        "bg": "#1a0a00",
        "fg": "#ff8c00",
        "prompt": "#ffaa00",
        "error": "#ff2200",
        "info": "#ffcc44",
        "warn": "#ff6600",
        "exito": "#88ff00",
        "cursor": "#ffaa00",
        "seleccion": "#3a1a00",
    },
    "claro": {
        "bg": "#f5f5f5",
        "fg": "#1a1a1a",
        "prompt": "#006699",
        "error": "#cc0000",
        "info": "#005599",
        "warn": "#cc6600",
        "exito": "#007700",
        "cursor": "#006699",
        "seleccion": "#cce5ff",
    },
    "ciberpunk": {
        "bg": "#0a0014",
        "fg": "#ff00ff",
        "prompt": "#00ffff",
        "error": "#ff0055",
        "info": "#ff00ff",
        "warn": "#ffff00",
        "exito": "#00ff88",
        "cursor": "#00ffff",
        "seleccion": "#1a0033",
    },
}

TEMA_DEFAULT = "oscuro"
FUENTE_DEFAULT = ("Consolas", 12)
MAX_HISTORIAL = 1000


# ── Utilidades de persistencia ─────────────────────────────────────────────────
def cargar_json(ruta: str, default):
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def guardar_json(ruta: str, datos):
    try:
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
    except OSError:
        pass
