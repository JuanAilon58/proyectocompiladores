"""
Despachador central de comandos.
Registra todos los módulos y resuelve el comando correcto.
"""

from typing import Callable
from core.ejecutor import Ejecutor
from core.sesion  import Sesion

from comandos.archivos  import CmdsArchivos
from comandos.sistema   import CmdsSistema
from comandos.red       import CmdsRed
from comandos.herram    import CmdsHerramientas
from comandos.terminal  import CmdsTerminal
from comandos.texto     import CmdsTexto


class Despachador:
    """Enruta comandos en español a su implementación."""

    def __init__(
        self,
        ejecutor: Ejecutor,
        sesion:   Sesion,
        get_dir:  Callable[[], str],
        set_dir:  Callable[[str], None],
        escribir: Callable[[str, str], None],
        ui_ref=None,
    ):
        contexto = dict(
            ejecutor=ejecutor,
            sesion=sesion,
            get_dir=get_dir,
            set_dir=set_dir,
            escribir=escribir,
            ui=ui_ref,
        )

        modulos = [
            CmdsArchivos(contexto),
            CmdsSistema(contexto),
            CmdsRed(contexto),
            CmdsHerramientas(contexto),
            CmdsTerminal(contexto),
            CmdsTexto(contexto),
        ]

        self._tabla: dict[str, Callable] = {}
        self._ayuda: dict[str, dict]     = {}   # grupo -> {cmd: desc}

        for mod in modulos:
            for cmd, fn in mod.registrar().items():
                self._tabla[cmd.lower()] = fn
            if hasattr(mod, "ayuda"):
                for grupo, cmds in mod.ayuda().items():
                    self._ayuda.setdefault(grupo, {}).update(cmds)

        self._sesion  = sesion
        self._escribir = escribir
        self._ejecutor = ejecutor

    # ── API pública ────────────────────────────────────────────────────────────
    def despachar(self, entrada: str) -> None:
        entrada = entrada.strip()
        if not entrada:
            return

        self._sesion.agregar_historial(entrada)
        partes = entrada.split()
        nombre = partes[0].lower()
        args   = partes[1:]

        # 1. Resolver alias
        alias = self._sesion.resolver_alias(nombre)
        if alias:
            nueva = alias + (" " + " ".join(args) if args else "")
            partes = nueva.split()
            nombre = partes[0].lower()
            args   = partes[1:]

        # 2. Buscar en tabla
        if nombre in self._tabla:
            try:
                self._tabla[nombre](args)
            except Exception as e:
                self._escribir(f"Error en '{nombre}': {e}", "error")
            return

        # 3. Comandos de dos palabras  (ej: "crear carpeta")
        if args:
            nombre2 = f"{nombre}_{args[0].lower()}"
            if nombre2 in self._tabla:
                try:
                    self._tabla[nombre2](args[1:])
                except Exception as e:
                    self._escribir(f"Error en '{nombre2}': {e}", "error")
                return

        # 4. Intentar ejecutar directamente en el sistema
        self._ejecutor.ejecutar(partes)

    @property
    def comandos_disponibles(self) -> list[str]:
        return sorted(self._tabla.keys())

    @property
    def ayuda_por_grupo(self) -> dict[str, dict]:
        return self._ayuda
