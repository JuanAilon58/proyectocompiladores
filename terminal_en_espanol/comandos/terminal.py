"""
Módulo: Configuración de la Terminal
Comandos: color, titulo, transparencia, fuente, tema, alias,
          historial, limpiar, salir, reiniciar, esperar, ayuda, version
"""

import os
from core.config import TEMAS, VERSION, APP_NAME
from comandos.base import ModuloBase


class CmdsTerminal(ModuloBase):

    def registrar(self):
        return {
            "color":          self.cambiar_color,
            "titulo":         self.cambiar_titulo,
            "transparencia":  self.transparencia,
            "fuente":         self.cambiar_fuente,
            "tema":           self.cambiar_tema,
            "temas":          self.listar_temas,
            "alias":          self.gestionar_alias,
            "aliases":        self.listar_aliases,
            "historial":      self.ver_historial,
            "limpiar_hist":   self.limpiar_historial,
            "limpiar":        self.limpiar_pantalla,
            "cls":            self.limpiar_pantalla,
            "clear":          self.limpiar_pantalla,
            "salir":          self.salir,
            "exit":           self.salir,
            "quit":           self.salir,
            "reiniciar":      self.reiniciar_terminal,
            "esperar":        self.esperar,
            "sleep":          self.esperar,
            "ayuda":          self.ayuda_cmd,
            "help":           self.ayuda_cmd,
            "version":        self.mostrar_version,
            "config":         self.ver_config,
        }

    def ayuda(self):
        return {
            "Terminal & Configuración": {
                "color <color>":       "Cambiar color del texto (ej: color green)",
                "titulo <texto>":      "Cambiar título de la ventana",
                "transparencia <0-100>": "Ajustar transparencia",
                "fuente <tamaño>":     "Cambiar tamaño de fuente",
                "tema <nombre>":       "Cambiar tema (oscuro/matrix/retro/claro/ciberpunk)",
                "temas":               "Listar temas disponibles",
                "alias <nom> <cmd>":   "Crear alias de comando",
                "aliases":             "Ver todos los aliases",
                "historial [n]":       "Ver historial de comandos",
                "limpiar_hist":        "Borrar historial",
                "limpiar":             "Limpiar pantalla",
                "esperar <seg>":       "Pausar N segundos",
                "version":             "Ver versión de la terminal",
                "config":              "Ver configuración actual",
                "salir":               "Cerrar la terminal",
                "ayuda [cmd]":         "Mostrar ayuda general o de un comando",
            }
        }

    # ── Implementaciones ───────────────────────────────────────────────────────

    def cambiar_color(self, a):
        if not a:
            self._err("Uso: color <nombre_color>  ej: color green")
            return
        if self._ui:
            self._ui.cambiar_color_texto(a[0])
            self._ok(f"Color cambiado a: {a[0]}")

    def cambiar_titulo(self, a):
        titulo = " ".join(a) if a else APP_NAME
        if self._ui:
            self._ui.root.title(titulo)
            self._ok(f"Título: {titulo}")

    def transparencia(self, a):
        if not a:
            self._err("Uso: transparencia <0-100>")
            return
        try:
            val = max(10, min(100, int(a[0]))) / 100
            if self._ui:
                self._ui.root.attributes("-alpha", val)
            self._ok(f"Transparencia: {int(val*100)}%")
        except ValueError:
            self._err("Valor inválido.")

    def cambiar_fuente(self, a):
        if not a:
            self._err("Uso: fuente <tamaño>  ej: fuente 14")
            return
        try:
            tam = int(a[0])
            if self._ui:
                self._ui.cambiar_fuente(tam)
                self._sesion.fuente_tamaño = tam
            self._ok(f"Fuente: {tam}pt")
        except ValueError:
            self._err("Tamaño inválido.")

    def cambiar_tema(self, a):
        if not a:
            self._err(f"Uso: tema <nombre>  Temas: {', '.join(TEMAS.keys())}")
            return
        nombre = a[0].lower()
        if nombre not in TEMAS:
            self._err(f"Tema '{nombre}' no existe. Disponibles: {', '.join(TEMAS.keys())}")
            return
        if self._ui:
            self._ui.aplicar_tema(nombre)
            self._sesion.tema = nombre
        self._ok(f"Tema aplicado: {nombre}")

    def listar_temas(self, a):
        self._info("Temas disponibles:")
        for nombre in TEMAS:
            marca = " ← actual" if nombre == self._sesion.tema else ""
            self._escribir(f"  • {nombre}{marca}", "info")

    def gestionar_alias(self, a):
        if len(a) < 2:
            self._err("Uso: alias <nombre> <comando>")
            return
        nombre  = a[0]
        comando = " ".join(a[1:])
        self._sesion.agregar_alias(nombre, comando)
        self._ok(f"Alias creado: {nombre} → {comando}")

    def listar_aliases(self, a):
        aliases = self._sesion.aliases
        if not aliases:
            self._info("No hay aliases definidos.")
            return
        self._info(f"Aliases ({len(aliases)}):")
        for nom, cmd in sorted(aliases.items()):
            self._escribir(f"  {nom:15} → {cmd}", "info")

    def ver_historial(self, a):
        hist = self._sesion.historial
        n    = int(a[0]) if a and a[0].isdigit() else 50
        hist = hist[-n:]
        if not hist:
            self._info("Historial vacío.")
            return
        self._info(f"Últimos {len(hist)} comandos:")
        for i, cmd in enumerate(hist, 1):
            self._escribir(f"  {i:3}  {cmd}", "normal")

    def limpiar_historial(self, a):
        self._sesion.limpiar_historial()
        self._ok("Historial eliminado.")

    def limpiar_pantalla(self, a):
        if self._ui:
            self._ui.limpiar_consola()

    def salir(self, a):
        if self._ui:
            self._ui.root.destroy()

    def reiniciar_terminal(self, a):
        if self._ui:
            self._ui.limpiar_consola()
            self._ui.mostrar_bienvenida()

    def esperar(self, a):
        secs = int(a[0]) if a and a[0].isdigit() else 3
        self._info(f"Esperando {secs}s...")
        if self._ui:
            self._ui.root.after(secs * 1000,
                                lambda: self._ok("¡Listo!"))

    def ayuda_cmd(self, a):
        if self._ui:
            self._ui.mostrar_ayuda(a[0] if a else None)
        else:
            self._info("Ayuda no disponible en modo sin GUI.")

    def mostrar_version(self, a):
        self._info(f"{APP_NAME} v{VERSION}")

    def ver_config(self, a):
        self._info("─── Configuración actual ───")
        self._escribir(f"  Tema:        {self._sesion.tema}", "normal")
        self._escribir(f"  Fuente:      Consolas {self._sesion.fuente_tamaño}pt", "normal")
        self._escribir(f"  Directorio:  {self._get_dir()}", "normal")
        self._escribir(f"  Aliases:     {len(self._sesion.aliases)}", "normal")
        self._escribir(f"  Historial:   {len(self._sesion.historial)} entradas", "normal")
