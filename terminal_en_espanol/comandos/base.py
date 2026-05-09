"""
Clase base para todos los módulos de comandos.
Provee acceso al contexto compartido (ejecutor, sesión, UI).
"""

from typing import Callable


class ModuloBase:
    """Clase base que todos los módulos de comandos deben extender."""

    def __init__(self, contexto: dict):
        self._ej       = contexto["ejecutor"]
        self._sesion   = contexto["sesion"]
        self._get_dir  = contexto["get_dir"]
        self._set_dir  = contexto["set_dir"]
        self._escribir = contexto["escribir"]
        self._ui       = contexto.get("ui")

    # Helpers
    def _ok(self, msg: str) -> None:
        self._escribir(msg, "exito")

    def _info(self, msg: str) -> None:
        self._escribir(msg, "info")

    def _err(self, msg: str) -> None:
        self._escribir(msg, "error")

    def _warn(self, msg: str) -> None:
        self._escribir(msg, "warn")

    def _run(self, args: list[str]) -> None:
        """Ejecuta en hilo (no bloqueante)."""
        self._ej.ejecutar(args)

    def _run_sync(self, args: list[str]) -> tuple[str, str]:
        """Ejecuta y devuelve (stdout, stderr)."""
        return self._ej.ejecutar_sync(args)

    def registrar(self) -> dict[str, Callable]:
        """Debe devolver {nombre_comando: método_handler}."""
        raise NotImplementedError

    def ayuda(self) -> dict[str, dict[str, str]]:
        """Devuelve {grupo: {cmd: descripción}}. Opcional."""
        return {}
