import os
import subprocess
import shutil
import webbrowser
from datetime import datetime
import tkinter as tk
from tkinter import scrolledtext

class CMD_Espanol_GUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Terminal en Español - Pro Edition")
        self.root.geometry("900x600")
        self.root.configure(bg="black")

        self.directorio_actual = os.getcwd()
        self.historial_comandos = []
        self.aliases = {}

        # Diccionario de traducción MASIVO
        self.comandos = {
            # Gestión de Archivos/Carpetas
            "dir": self.cmd_dir,
            "cambiar": self.cmd_cd,
            "crear_carpeta": self.cmd_mkdir,
            "eliminar_carpeta": self.cmd_rmdir,
            "eliminar": self.cmd_del,
            "copiar": self.cmd_copy,
            "mover": self.cmd_move,
            "renombrar": self.cmd_ren,
            "leer": self.cmd_type,
            "buscar": self.cmd_find,
            "atributos": self.cmd_attrib,
            "arbol": self.cmd_tree,
            "donde": self.cmd_where,
            "ver_ocultos": self.cmd_hidden,
            "comparar": self.cmd_fc,
            "ordenar": self.cmd_sort,
            "etiqueta": self.cmd_vol,
            "encriptar": self.cmd_cipher,
            "permisos": self.cmd_icacls,

            # Sistema y Procesos
            "salir": self.cmd_salir,
            "limpiar": self.cmd_cls,
            "ver": self.cmd_ver,
            "sistema": self.cmd_systeminfo,
            "procesos": self.cmd_tasklist,
            "detener": self.cmd_taskkill,
            "quiensoy": self.cmd_whoami,
            "usuario": self.cmd_user,
            "memoria": self.cmd_mem,
            "disco": self.cmd_wmic_disk,
            "tiempo_activo": self.cmd_uptime,
            "servicios": self.cmd_services,
            "drivers": self.cmd_drivers,
            "apagar": self.cmd_shutdown,
            "suspender": self.cmd_suspend,
            "variables": self.cmd_env,
            "tareas_prog": self.cmd_schtasks,
            "verificar_disco": self.cmd_chkdsk,

            # Red y Conectividad
            "red": self.cmd_netstat,
            "ping": self.cmd_ping,
            "ip": self.cmd_ipconfig,
            "rastrear": self.cmd_tracert,
            "dns": self.cmd_nslookup,
            "wifi": self.cmd_wifi,
            "puertos": self.cmd_ports,

            # Productividad y Herramientas
            "eco": self.cmd_echo,
            "fecha": self.cmd_fecha,
            "hora": self.cmd_hora,
            "abrir": self.cmd_start,
            "notas": self.cmd_notepad,
            "calculadora": self.cmd_calc,
            "descargar": self.cmd_download,
            "clima": self.cmd_weather,
            "beep": self.cmd_beep,

            # Configuración y Sesión
            "color": self.cmd_color,
            "titulo": self.cmd_title,
            "transparencia": self.cmd_alpha,
            "fuente": self.cmd_font,
            "alias": self.cmd_alias,
            "historial": self.cmd_history,
            "reiniciar": self.cmd_restart,
            "esperar": self.cmd_timeout,
            "ayuda": self.cmd_help,
            "ejecutar": self.cmd_ejecutar
        }

        # GUI Components
        self.texto_consola = scrolledtext.ScrolledText(
            root, bg="black", fg="white", insertbackground="white", 
            font=("Consolas", 12), state='disabled'
        )
        self.texto_consola.pack(expand=True, fill='both', padx=5, pady=5)

        self.frame_input = tk.Frame(root, bg="black")
        self.frame_input.pack(fill='x', padx=5, pady=5)

        self.label_prompt = tk.Label(
            self.frame_input, text=f"{self.directorio_actual}>", 
            bg="black", fg="white", font=("Consolas", 12)
        )
        self.label_prompt.pack(side='left')

        self.entry_comando = tk.Entry(
            self.frame_input, bg="black", fg="white", insertbackground="white", 
            font=("Consolas", 12), relief='flat'
        )
        self.entry_comando.pack(side='left', expand=True, fill='x')
        self.entry_comando.bind("<Return>", self.ejecutar_desde_gui)
        self.entry_comando.focus_set()

        self.escribir_en_consola("Terminal Pro en Español lista. Escribe 'ayuda' para comenzar.\n")

    def escribir_en_consola(self, mensaje):
        self.texto_consola.config(state='normal')
        self.texto_consola.insert(tk.END, mensaje + "\n")
        self.texto_consola.see(tk.END)
        self.texto_consola.config(state='disabled')

    def ejecutar_desde_gui(self, event):
        entrada = self.entry_comando.get().strip()
        if not entrada: return
        self.historial_comandos.append(entrada)
        self.escribir_en_consola(f"{self.directorio_actual}> {entrada}")
        self.entry_comando.delete(0, tk.END)
        self.procesar(entrada)
        self.label_prompt.config(text=f"{self.directorio_actual}>")

    def procesar(self, entrada):
        partes = entrada.split()
        if not partes: return
        
        cmd_intento = partes[0].lower()

        # Check Aliases first
        if cmd_intento in self.aliases:
            entrada = self.aliases[cmd_intento] + " " + " ".join(partes[1:])
            partes = entrada.split()
            cmd_intento = partes[0].lower()

        if cmd_intento in self.comandos:
            self.comandos[cmd_intento](partes[1:])
            return

        # Double word commands (ej: crear carpeta)
        if len(partes) >= 2:
            cmd_dos = f"{partes[0].lower()}_{partes[1].lower()}"
            if cmd_dos in self.comandos:
                self.comandos[cmd_dos](partes[2:])
                return

        self.cmd_ejecutar(partes)

    # ==========================================
    # IMPLEMENTACIÓN DE COMANDOS
    # ==========================================

    # --- Archivos ---
    def cmd_dir(self, a): self.cmd_ejecutar(["dir"] + a)
    def cmd_cd(self, a):
        if not a: self.escribir_en_consola(self.directorio_actual); return
        ruta = os.path.abspath(os.path.join(self.directorio_actual, a[0]))
        if os.path.isdir(ruta): os.chdir(ruta); self.directorio_actual = ruta
        else: self.escribir_en_consola(f"Error: Carpeta no encontrada.")
    def cmd_mkdir(self, a): self.cmd_ejecutar(["mkdir"] + a)
    def cmd_rmdir(self, a): self.cmd_ejecutar(["rmdir", "/s", "/q"] + a)
    def cmd_del(self, a): self.cmd_ejecutar(["del", "/q"] + a)
    def cmd_copy(self, a): self.cmd_ejecutar(["copy"] + a)
    def cmd_move(self, a): self.cmd_ejecutar(["move"] + a)
    def cmd_ren(self, a): self.cmd_ejecutar(["ren"] + a)
    def cmd_type(self, a): self.cmd_ejecutar(["type"] + a)
    def cmd_find(self, a): 
        if len(a) < 2: return
        self.cmd_ejecutar(["find", f'"{a[0]}"', a[1]])
    def cmd_attrib(self, a): self.cmd_ejecutar(["attrib"] + a)
    def cmd_tree(self, a): self.cmd_ejecutar(["tree"])
    def cmd_where(self, a): self.cmd_ejecutar(["where"] + a)
    def cmd_hidden(self, a): self.cmd_ejecutar(["dir", "/a"])
    def cmd_fc(self, a): self.cmd_ejecutar(["fc"] + a)
    def cmd_sort(self, a): self.cmd_ejecutar(["sort"] + a)
    def cmd_vol(self, a): self.cmd_ejecutar(["vol"])
    def cmd_cipher(self, a): self.cmd_ejecutar(["cipher"] + a)
    def cmd_icacls(self, a): self.cmd_ejecutar(["icacls"] + a)

    # --- Sistema ---
    def cmd_salir(self, a): self.root.destroy()
    def cmd_cls(self, a):
        self.texto_consola.config(state='normal')
        self.texto_consola.delete('1.0', tk.END)
        self.texto_consola.config(state='disabled')
    def cmd_ver(self, a): self.cmd_ejecutar(["ver"])
    def cmd_systeminfo(self, a): self.cmd_ejecutar(["systeminfo"])
    def cmd_tasklist(self, a): self.cmd_ejecutar(["tasklist"])
    def cmd_taskkill(self, a):
        if not a: return
        tipo = "/PID" if a[0].isdigit() else "/IM"
        self.cmd_ejecutar(["taskkill", "/F", tipo, a[0]])
    def cmd_whoami(self, a): self.cmd_ejecutar(["whoami"])
    def cmd_user(self, a): self.cmd_ejecutar(["net", "user"])
    def cmd_mem(self, a): self.cmd_ejecutar(["wmic", "OS", "get", "FreePhysicalMemory,TotalVisibleMemorySize", "/Value"])
    def cmd_wmic_disk(self, a): self.cmd_ejecutar(["wmic", "logicaldisk", "get", "name,size,freespace"])
    def cmd_uptime(self, a): self.cmd_ejecutar(["net", "stats", "srv"])
    def cmd_services(self, a): self.cmd_ejecutar(["sc", "query"])
    def cmd_drivers(self, a): self.cmd_ejecutar(["driverquery"])
    def cmd_shutdown(self, a): self.cmd_ejecutar(["shutdown", "/s", "/t", "60"])
    def cmd_suspend(self, a): self.cmd_ejecutar(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"])
    def cmd_env(self, a): self.cmd_ejecutar(["set"])
    def cmd_schtasks(self, a): self.cmd_ejecutar(["schtasks"])
    def cmd_chkdsk(self, a): self.cmd_ejecutar(["chkdsk"])

    # --- Red ---
    def cmd_netstat(self, a): self.cmd_ejecutar(["netstat", "-an"])
    def cmd_ping(self, a): self.cmd_ejecutar(["ping"] + a)
    def cmd_ipconfig(self, a): self.cmd_ejecutar(["ipconfig"])
    def cmd_tracert(self, a): self.cmd_ejecutar(["tracert"] + a)
    def cmd_nslookup(self, a): self.cmd_ejecutar(["nslookup"] + a)
    def cmd_wifi(self, a): self.cmd_ejecutar(["netsh", "wlan", "show", "profiles"])
    def cmd_ports(self, a): self.cmd_ejecutar(["netstat", "-ano", "|", "findstr", "LISTENING"])

    # --- Productividad ---
    def cmd_echo(self, a): self.escribir_en_consola(" ".join(a))
    def cmd_fecha(self, a): self.escribir_en_consola(datetime.now().strftime("%Y-%m-%d"))
    def cmd_hora(self, a): self.escribir_en_consola(datetime.now().strftime("%H:%M:%S"))
    def cmd_start(self, a): 
        if not a: return
        if "http" in a[0]: webbrowser.open(a[0])
        else: os.startfile(a[0])
    def cmd_notepad(self, a): subprocess.Popen(["notepad"])
    def cmd_calc(self, a): subprocess.Popen(["calc"])
    def cmd_download(self, a): 
        if not a: return
        self.cmd_ejecutar(["curl", "-O", a[0]])
    def cmd_weather(self, a): 
        loc = a[0] if a else ""
        self.cmd_ejecutar(["curl", f"wttr.in/{loc}?0"])
    def cmd_beep(self, a): self.root.bell()

    # --- Configuración ---
    def cmd_color(self, a):
        if not a: return
        try: self.texto_consola.config(fg=a[0]); self.entry_comando.config(fg=a[0]); self.label_prompt.config(fg=a[0])
        except: pass
    def cmd_title(self, a): self.root.title(" ".join(a))
    def cmd_alpha(self, a):
        try: self.root.attributes("-alpha", float(a[0])/100)
        except: pass
    def cmd_font(self, a):
        try: self.texto_consola.config(font=("Consolas", int(a[0]))); self.entry_comando.config(font=("Consolas", int(a[0])))
        except: pass
    def cmd_alias(self, a):
        if len(a) < 2: return
        self.aliases[a[0]] = a[1]
        self.escribir_en_consola(f"Alias creado: {a[0]} -> {a[1]}")
    def cmd_history(self, a):
        for i, c in enumerate(self.historial_comandos): self.escribir_en_consola(f"{i}: {c}")
    def cmd_restart(self, a): self.cmd_cls(None); self.escribir_en_consola("Terminal Pro reiniciada.\n")
    def cmd_timeout(self, a):
        s = int(a[0]) if a else 3
        self.escribir_en_consola(f"Esperando {s}s..."); self.root.after(s*1000, lambda: self.escribir_en_consola("Listo."))

    def cmd_help(self, a):
        self.escribir_en_consola("=== LISTA DE COMANDOS PRO (60+) ===")
        grupos = {
            "Archivos": ["dir", "cambiar", "crear_carpeta", "eliminar", "copiar", "mover", "renombrar", "leer", "arbol", "ver_ocultos"],
            "Sistema": ["sistema", "procesos", "detener", "memoria", "disco", "servicios", "apagar", "suspender", "variables"],
            "Red": ["ip", "ping", "red", "rastrear", "dns", "wifi", "puertos"],
            "Herramientas": ["abrir", "notas", "calculadora", "descargar", "clima", "eco", "fecha", "hora"],
            "Terminal": ["color", "titulo", "transparencia", "fuente", "alias", "historial", "reiniciar", "limpiar", "salir"]
        }
        for g, cs in grupos.items():
            self.escribir_en_consola(f"\n[{g}]:")
            self.escribir_en_consola(", ".join(cs))

    def cmd_ejecutar(self, a):
        if not a: return
        try:
            res = subprocess.run(" ".join(a), shell=True, capture_output=True, text=True, encoding='latin-1')
            if res.stdout: self.escribir_en_consola(res.stdout.strip())
            if res.stderr: self.escribir_en_consola(f"Error: {res.stderr.strip()}")
        except Exception as e: self.escribir_en_consola(f"Error: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = CMD_Espanol_GUI(root)
    root.mainloop()
