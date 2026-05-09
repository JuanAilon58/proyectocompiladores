"""
Gestión de sesión: historial, aliases y preferencias persistentes.
"""

from core.config import (
    HIST_FILE, ALIAS_FILE, PREF_FILE,
    MAX_HISTORIAL, TEMA_DEFAULT, FUENTE_DEFAULT,
    cargar_json, guardar_json,
)


class Sesion:
    """Almacena y persiste el estado de la sesión del usuario."""

    def __init__(self):
        self._historial: list[str]       = cargar_json(HIST_FILE, [])
        self._aliases:   dict[str, str]  = cargar_json(ALIAS_FILE, {})
        self._prefs:     dict            = cargar_json(PREF_FILE, {})
        self._indice_hist: int           = len(self._historial)

    # ── Historial ──────────────────────────────────────────────────────────────
    def agregar_historial(self, cmd: str) -> None:
        if cmd and (not self._historial or self._historial[-1] != cmd):
            self._historial.append(cmd)
            if len(self._historial) > MAX_HISTORIAL:
                self._historial = self._historial[-MAX_HISTORIAL:]
        self._indice_hist = len(self._historial)
        guardar_json(HIST_FILE, self._historial)

    def anterior(self) -> str | None:
        if self._indice_hist > 0:
            self._indice_hist -= 1
            return self._historial[self._indice_hist]
        return None

    def siguiente(self) -> str | None:
        if self._indice_hist < len(self._historial) - 1:
            self._indice_hist += 1
            return self._historial[self._indice_hist]
        self._indice_hist = len(self._historial)
        return ""

    def resetear_indice(self) -> None:
        self._indice_hist = len(self._historial)

    @property
    def historial(self) -> list[str]:
        return list(self._historial)

    def limpiar_historial(self) -> None:
        self._historial.clear()
        self._indice_hist = 0
        guardar_json(HIST_FILE, self._historial)

    # ── Aliases ────────────────────────────────────────────────────────────────
    def agregar_alias(self, nombre: str, comando: str) -> None:
        self._aliases[nombre] = comando
        guardar_json(ALIAS_FILE, self._aliases)

    def eliminar_alias(self, nombre: str) -> bool:
        if nombre in self._aliases:
            del self._aliases[nombre]
            guardar_json(ALIAS_FILE, self._aliases)
            return True
        return False

    def resolver_alias(self, nombre: str) -> str | None:
        return self._aliases.get(nombre)

    @property
    def aliases(self) -> dict[str, str]:
        return dict(self._aliases)

    # ── Preferencias ───────────────────────────────────────────────────────────
    def get_pref(self, clave: str, default=None):
        return self._prefs.get(clave, default)

    def set_pref(self, clave: str, valor) -> None:
        self._prefs[clave] = valor
        guardar_json(PREF_FILE, self._prefs)

    @property
    def tema(self) -> str:
        return self._prefs.get("tema", TEMA_DEFAULT)

    @tema.setter
    def tema(self, valor: str) -> None:
        self.set_pref("tema", valor)

    @property
    def fuente_tamaño(self) -> int:
        return self._prefs.get("fuente_tamaño", FUENTE_DEFAULT[1])

    @fuente_tamaño.setter
    def fuente_tamaño(self, valor: int) -> None:
        self.set_pref("fuente_tamaño", valor)
