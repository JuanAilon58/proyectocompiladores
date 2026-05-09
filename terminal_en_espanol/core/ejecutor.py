"""
Motor de ejecución de comandos del sistema.
Corre comandos en hilos para no bloquear la GUI.
"""

import subprocess
import threading
import shlex
from typing import Callable


class Ejecutor:
    """Ejecuta comandos del sistema de forma segura y no bloqueante."""

    ENCODING_INTENTOS = ["utf-8", "latin-1", "cp1252"]

    def __init__(self, directorio: str, callback_salida: Callable[[str, str], None]):
        """
        Args:
            directorio:      Directorio de trabajo actual.
            callback_salida: Función(texto, tipo) llamada con el resultado.
                             tipo = 'normal' | 'error' | 'info'
        """
        self.directorio = directorio
        self.callback = callback_salida
        self._proceso_activo: subprocess.Popen | None = None
        self._lock = threading.Lock()

    def ejecutar(self, argumentos: list[str]) -> None:
        """Ejecuta un comando en hilo secundario."""
        if not argumentos:
            return
        hilo = threading.Thread(
            target=self._ejecutar_bg,
            args=(argumentos,),
            daemon=True,
        )
        hilo.start()

    def ejecutar_sync(self, argumentos: list[str]) -> tuple[str, str]:
        """Ejecuta y devuelve (stdout, stderr) sincrónicamente."""
        cmd = " ".join(argumentos)
        for enc in self.ENCODING_INTENTOS:
            try:
                res = subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    cwd=self.directorio,
                    encoding=enc,
                    errors="replace",
                    timeout=30,
                )
                return res.stdout.strip(), res.stderr.strip()
            except subprocess.TimeoutExpired:
                return "", "Error: El comando excedió el tiempo límite (30s)."
            except UnicodeDecodeError:
                continue
            except Exception as e:
                return "", f"Error interno: {e}"
        return "", "Error: No se pudo decodificar la salida."

    def interrumpir(self) -> None:
        """Intenta detener el proceso activo (Ctrl+C)."""
        with self._lock:
            if self._proceso_activo:
                try:
                    self._proceso_activo.terminate()
                    self.callback("^C — Proceso interrumpido.", "warn")
                except Exception:
                    pass
                finally:
                    self._proceso_activo = None

    # ── Privado ────────────────────────────────────────────────────────────────
    def _ejecutar_bg(self, argumentos: list[str]) -> None:
        cmd = " ".join(argumentos)
        for enc in self.ENCODING_INTENTOS:
            try:
                with self._lock:
                    proceso = subprocess.Popen(
                        cmd,
                        shell=True,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        cwd=self.directorio,
                        encoding=enc,
                        errors="replace",
                    )
                    self._proceso_activo = proceso

                stdout, stderr = proceso.communicate(timeout=60)

                with self._lock:
                    self._proceso_activo = None

                if stdout.strip():
                    self.callback(stdout.strip(), "normal")
                if stderr.strip():
                    self.callback(stderr.strip(), "error")
                return

            except subprocess.TimeoutExpired:
                with self._lock:
                    if self._proceso_activo:
                        self._proceso_activo.kill()
                        self._proceso_activo = None
                self.callback("Error: Tiempo de espera agotado (60s).", "error")
                return
            except UnicodeDecodeError:
                continue
            except Exception as e:
                with self._lock:
                    self._proceso_activo = None
                self.callback(f"Error: {e}", "error")
                return

        with self._lock:
            self._proceso_activo = None
        self.callback("Error: No se pudo decodificar la salida del comando.", "error")
