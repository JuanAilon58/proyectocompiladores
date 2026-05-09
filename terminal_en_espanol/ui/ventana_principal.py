"""
Ventana principal de la Terminal Pro.
GUI con temas, autocompletado, navegación por historial,
múltiples pestañas y colores por tipo de output.
"""

import os
import tkinter as tk
from tkinter import scrolledtext, ttk, messagebox
from datetime import datetime

from core.config   import TEMAS, APP_NAME, VERSION, TEMA_DEFAULT, FUENTE_DEFAULT
from core.sesion   import Sesion
from core.ejecutor import Ejecutor
from core.despachador import Despachador


class Consola(tk.Frame):
    """Pestaña individual de terminal."""

    def __init__(self, parent, sesion: Sesion, tema: dict, fuente_tam: int, numero: int):
        super().__init__(parent, bg=tema["bg"])
        self.sesion     = sesion
        self.tema       = tema
        self.fuente_tam = fuente_tam
        self.numero     = numero
        self._dir_actual = os.getcwd()
        self._cronometro_inicio = None

        self._construir_ui()
        self._crear_motor()

    # ── Construcción de la UI ─────────────────────────────────────────────────

    def _construir_ui(self):
        t = self.tema

        # Área de texto principal
        self.texto = scrolledtext.ScrolledText(
            self,
            bg=t["bg"], fg=t["fg"],
            insertbackground=t["cursor"],
            selectbackground=t["seleccion"],
            font=("Consolas", self.fuente_tam),
            state="disabled",
            relief="flat",
            wrap=tk.WORD,
            padx=8, pady=4,
        )
        self.texto.pack(expand=True, fill="both")

        # Configurar tags de color
        for tipo, color in [
            ("normal",  t["fg"]),
            ("error",   t["error"]),
            ("info",    t["info"]),
            ("warn",    t["warn"]),
            ("exito",   t["exito"]),
            ("prompt",  t["prompt"]),
            ("dim",     "#555555"),
        ]:
            self.texto.tag_configure(tipo, foreground=color)

        # Frame de entrada
        frame_input = tk.Frame(self, bg=t["bg"])
        frame_input.pack(fill="x", padx=5, pady=(0, 5))

        self.lbl_prompt = tk.Label(
            frame_input,
            text=self._prompt_txt(),
            bg=t["bg"], fg=t["prompt"],
            font=("Consolas", self.fuente_tam),
        )
        self.lbl_prompt.pack(side="left")

        self.entrada = tk.Entry(
            frame_input,
            bg=t["bg"], fg=t["fg"],
            insertbackground=t["cursor"],
            font=("Consolas", self.fuente_tam),
            relief="flat",
        )
        self.entrada.pack(side="left", expand=True, fill="x")
        self.entrada.bind("<Return>",   self._on_enter)
        self.entrada.bind("<Up>",       self._hist_anterior)
        self.entrada.bind("<Down>",     self._hist_siguiente)
        self.entrada.bind("<Tab>",      self._autocompletar)
        self.entrada.bind("<Control-c>", self._interrumpir)
        self.entrada.bind("<Control-l>", lambda e: self.limpiar_consola())
        self.entrada.focus_set()

    def _crear_motor(self):
        self.ejecutor = Ejecutor(
            directorio=self._dir_actual,
            callback_salida=self.escribir,
        )
        self.despachador = Despachador(
            ejecutor=self.ejecutor,
            sesion=self.sesion,
            get_dir=self.get_dir,
            set_dir=self.set_dir,
            escribir=self.escribir,
            ui_ref=self,
        )
        self.mostrar_bienvenida()

    # ── API pública ───────────────────────────────────────────────────────────

    def escribir(self, texto: str, tipo: str = "normal"):
        """Escribe en la consola desde cualquier hilo."""
        self.texto.after(0, self._escribir_seguro, texto, tipo)

    def _escribir_seguro(self, texto: str, tipo: str):
        self.texto.config(state="normal")
        self.texto.insert(tk.END, texto + "\n", tipo)
        self.texto.see(tk.END)
        self.texto.config(state="disabled")

    def limpiar_consola(self):
        self.texto.config(state="normal")
        self.texto.delete("1.0", tk.END)
        self.texto.config(state="disabled")

    def get_dir(self) -> str:
        return self._dir_actual

    def set_dir(self, nueva: str):
        self._dir_actual = nueva
        self.ejecutor.directorio = nueva
        self.lbl_prompt.config(text=self._prompt_txt())

    def cambiar_color_texto(self, color: str):
        try:
            self.texto.config(fg=color)
            self.entrada.config(fg=color)
        except tk.TclError:
            self.escribir("Color no válido.", "error")

    def cambiar_fuente(self, tam: int):
        fuente = ("Consolas", tam)
        self.texto.config(font=fuente)
        self.entrada.config(font=fuente)
        self.lbl_prompt.config(font=fuente)
        self.fuente_tam = tam

    def aplicar_tema(self, nombre: str):
        t = TEMAS[nombre]
        self.tema = t
        self.texto.config(bg=t["bg"], fg=t["fg"],
                          insertbackground=t["cursor"],
                          selectbackground=t["seleccion"])
        self.entrada.config(bg=t["bg"], fg=t["fg"],
                            insertbackground=t["cursor"])
        self.lbl_prompt.config(bg=t["bg"], fg=t["prompt"])
        self.config(bg=t["bg"])
        for tipo, color in [
            ("normal", t["fg"]), ("error", t["error"]),
            ("info", t["info"]), ("warn", t["warn"]),
            ("exito", t["exito"]), ("prompt", t["prompt"]),
        ]:
            self.texto.tag_configure(tipo, foreground=color)

    def mostrar_bienvenida(self):
        self.escribir(f"╔══════════════════════════════════════╗", "info")
        self.escribir(f"║  {APP_NAME} v{VERSION}   ║", "info")
        self.escribir(f"║  Escribe 'ayuda' para ver comandos   ║", "info")
        self.escribir(f"╚══════════════════════════════════════╝", "info")
        self.escribir(f"  {datetime.now().strftime('%A %d/%m/%Y  %H:%M')}", "dim")
        self.escribir("", "normal")

    def mostrar_ayuda(self, cmd_especifico=None):
        grupos = self.despachador.ayuda_por_grupo
        if not grupos:
            self.escribir("Sin ayuda disponible.", "warn")
            return
        self.escribir("", "normal")
        for grupo, cmds in grupos.items():
            self.escribir(f"┌─ {grupo} {'─'*(38-len(grupo))}┐", "info")
            for nombre, desc in sorted(cmds.items()):
                self.escribir(f"│  {nombre:<28} {desc}", "normal")
            self.escribir(f"└{'─'*40}┘", "info")
        self.escribir("", "normal")

    def iniciar_temporizador(self, segundos: int):
        self._temporizador_restante = segundos
        self._tick_temporizador()

    def _tick_temporizador(self):
        if self._temporizador_restante <= 0:
            self.escribir("⏱ ¡Tiempo!", "exito")
            self.root.bell()
            return
        self.escribir(f"⏱ {self._temporizador_restante}s restantes...", "info")
        self._temporizador_restante -= 1
        self.after(1000, self._tick_temporizador)

    def iniciar_cronometro(self):
        self._cronometro_inicio = datetime.now()
        self.escribir("⏱ Cronómetro iniciado. Escribe 'detener_crono' para ver el tiempo.", "info")

    # ── Eventos ───────────────────────────────────────────────────────────────

    def _on_enter(self, event):
        cmd = self.entrada.get().strip()
        if not cmd:
            return
        self.escribir(f"{self._prompt_txt()} {cmd}", "prompt")
        self.entrada.delete(0, tk.END)
        self.sesion.resetear_indice()
        self.despachador.despachar(cmd)
        self.lbl_prompt.config(text=self._prompt_txt())

    def _hist_anterior(self, event):
        val = self.sesion.anterior()
        if val is not None:
            self.entrada.delete(0, tk.END)
            self.entrada.insert(0, val)
        return "break"

    def _hist_siguiente(self, event):
        val = self.sesion.siguiente()
        if val is not None:
            self.entrada.delete(0, tk.END)
            self.entrada.insert(0, val)
        return "break"

    def _autocompletar(self, event):
        """Autocompletado de comandos y rutas."""
        texto_actual = self.entrada.get()
        partes = texto_actual.split()

        if not partes or (len(partes) == 1 and not texto_actual.endswith(" ")):
            # Autocompletar nombre de comando
            prefijo = partes[0].lower() if partes else ""
            coincidencias = [c for c in self.despachador.comandos_disponibles
                             if c.startswith(prefijo)]
            if len(coincidencias) == 1:
                self.entrada.delete(0, tk.END)
                self.entrada.insert(0, coincidencias[0] + " ")
            elif len(coincidencias) > 1:
                self.escribir("  ".join(coincidencias), "dim")
        else:
            # Autocompletar ruta de archivo/directorio
            ultimo = partes[-1] if not texto_actual.endswith(" ") else ""
            directorio = self.get_dir()
            if os.sep in ultimo:
                directorio = os.path.dirname(os.path.join(directorio, ultimo))
                prefijo_arch = os.path.basename(ultimo)
            else:
                prefijo_arch = ultimo

            try:
                entradas = [e for e in os.listdir(directorio)
                            if e.lower().startswith(prefijo_arch.lower())]
                if len(entradas) == 1:
                    nueva_ruta = entradas[0]
                    if os.path.isdir(os.path.join(directorio, nueva_ruta)):
                        nueva_ruta += os.sep
                    nuevas_partes = partes[:-1] if not texto_actual.endswith(" ") else partes
                    self.entrada.delete(0, tk.END)
                    self.entrada.insert(0, " ".join(nuevas_partes) + " " + nueva_ruta)
                elif len(entradas) > 1:
                    self.escribir("  ".join(entradas[:10]), "dim")
            except OSError:
                pass

        return "break"

    def _interrumpir(self, event):
        self.ejecutor.interrumpir()
        return "break"

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _prompt_txt(self) -> str:
        dir_corto = self._dir_actual
        home = os.path.expanduser("~")
        if dir_corto.startswith(home):
            dir_corto = "~" + dir_corto[len(home):]
        return f"{dir_corto}>"

    @property
    def root(self):
        return self.winfo_toplevel()


class VentanaPrincipal:
    """Ventana principal con soporte de múltiples pestañas."""

    def __init__(self, root: tk.Tk):
        self.root  = root
        self.sesion = Sesion()
        tema_nombre = self.sesion.tema
        self.tema_actual = TEMAS.get(tema_nombre, TEMAS[TEMA_DEFAULT])
        self.fuente_tam  = self.sesion.fuente_tamaño
        self.consolas: list[Consola] = []

        self._configurar_ventana()
        self._construir_menu()
        self._construir_notebook()
        self._nueva_pestana()

    # ── Configuración inicial ─────────────────────────────────────────────────

    def _configurar_ventana(self):
        t = self.tema_actual
        self.root.title(APP_NAME)
        self.root.geometry("1000x650")
        self.root.configure(bg=t["bg"])
        self.root.minsize(600, 400)
        self.root.protocol("WM_DELETE_WINDOW", self._confirmar_salida)

    def _construir_menu(self):
        t = self.tema_actual
        barra = tk.Menu(self.root, bg=t["bg"], fg=t["fg"],
                        activebackground=t["seleccion"],
                        activeforeground=t["fg"], relief="flat")
        self.root.config(menu=barra)

        # ── Archivo
        m_archivo = tk.Menu(barra, tearoff=0, bg=t["bg"], fg=t["fg"])
        barra.add_cascade(label="Archivo", menu=m_archivo)
        m_archivo.add_command(label="Nueva pestaña        Ctrl+T",
                              command=self._nueva_pestana)
        m_archivo.add_command(label="Cerrar pestaña       Ctrl+W",
                              command=self._cerrar_pestana)
        m_archivo.add_separator()
        m_archivo.add_command(label="Salir                Alt+F4",
                              command=self._confirmar_salida)

        # ── Ver / Temas
        m_temas = tk.Menu(barra, tearoff=0, bg=t["bg"], fg=t["fg"])
        barra.add_cascade(label="Tema", menu=m_temas)
        from core.config import TEMAS
        for nombre_tema in TEMAS:
            m_temas.add_command(
                label=nombre_tema.capitalize(),
                command=lambda n=nombre_tema: self._aplicar_tema_global(n),
            )

        # ── Fuente
        m_fuente = tk.Menu(barra, tearoff=0, bg=t["bg"], fg=t["fg"])
        barra.add_cascade(label="Fuente", menu=m_fuente)
        for tam in [9, 10, 11, 12, 13, 14, 16, 18, 20]:
            m_fuente.add_command(
                label=f"{tam}pt",
                command=lambda s=tam: self._cambiar_fuente_global(s),
            )

        # ── Ayuda
        m_ayuda = tk.Menu(barra, tearoff=0, bg=t["bg"], fg=t["fg"])
        barra.add_cascade(label="Ayuda", menu=m_ayuda)
        m_ayuda.add_command(label="Ver comandos",
                            command=lambda: self._consola_activa().mostrar_ayuda())
        m_ayuda.add_command(label=f"Versión: {VERSION}", state="disabled")

        # Atajos de teclado
        self.root.bind("<Control-t>", lambda e: self._nueva_pestana())
        self.root.bind("<Control-w>", lambda e: self._cerrar_pestana())

    def _construir_notebook(self):
        t = self.tema_actual
        estilo = ttk.Style()
        estilo.theme_use("default")
        estilo.configure("TNotebook",
                         background=t["bg"], borderwidth=0)
        estilo.configure("TNotebook.Tab",
                         background=t["bg"], foreground=t["fg"],
                         padding=[10, 4], font=("Consolas", 10))
        estilo.map("TNotebook.Tab",
                   background=[("selected", t["seleccion"])],
                   foreground=[("selected", t["prompt"])])

        self.notebook = ttk.Notebook(self.root, style="TNotebook")
        self.notebook.pack(expand=True, fill="both")

    # ── Gestión de pestañas ───────────────────────────────────────────────────

    def _nueva_pestana(self):
        n = len(self.consolas) + 1
        consola = Consola(
            self.notebook,
            sesion=self.sesion,
            tema=self.tema_actual,
            fuente_tam=self.fuente_tam,
            numero=n,
        )
        self.consolas.append(consola)
        self.notebook.add(consola, text=f" Terminal {n} ")
        self.notebook.select(consola)

    def _cerrar_pestana(self):
        if len(self.consolas) <= 1:
            self._confirmar_salida()
            return
        idx = self.notebook.index(self.notebook.select())
        self.notebook.forget(idx)
        self.consolas.pop(idx)

    def _consola_activa(self) -> Consola:
        idx = self.notebook.index(self.notebook.select())
        return self.consolas[idx]

    # ── Temas y fuente global ─────────────────────────────────────────────────

    def _aplicar_tema_global(self, nombre: str):
        from core.config import TEMAS
        self.tema_actual = TEMAS[nombre]
        self.sesion.tema = nombre
        for consola in self.consolas:
            consola.aplicar_tema(nombre)
        self.root.configure(bg=self.tema_actual["bg"])

    def _cambiar_fuente_global(self, tam: int):
        self.fuente_tam = tam
        self.sesion.fuente_tamaño = tam
        for consola in self.consolas:
            consola.cambiar_fuente(tam)

    # ── Cierre ────────────────────────────────────────────────────────────────

    def _confirmar_salida(self):
        if messagebox.askokcancel("Salir", "¿Cerrar la terminal?"):
            self.root.destroy()

    # ── Delegación a consola activa (para ui_ref) ─────────────────────────────

    @property
    def root(self):
        return self._root

    @root.setter
    def root(self, v):
        self._root = v

    def mostrar_ayuda(self, cmd=None):
        self._consola_activa().mostrar_ayuda(cmd)

    def limpiar_consola(self):
        self._consola_activa().limpiar_consola()

    def mostrar_bienvenida(self):
        self._consola_activa().mostrar_bienvenida()

    def aplicar_tema(self, nombre):
        self._aplicar_tema_global(nombre)

    def cambiar_fuente(self, tam):
        self._cambiar_fuente_global(tam)

    def cambiar_color_texto(self, color):
        self._consola_activa().cambiar_color_texto(color)

    def iniciar_temporizador(self, secs):
        self._consola_activa().iniciar_temporizador(secs)

    def iniciar_cronometro(self):
        self._consola_activa().iniciar_cronometro()
