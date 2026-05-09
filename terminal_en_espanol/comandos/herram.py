"""
Módulo: Herramientas y Productividad
Comandos: abrir, notas, calculadora, descargar, clima, fecha, hora,
          temporizador, alarma, base64, hash, qr, moneda, calc_expr,
          traducir, beep, portapapeles, captura
"""

import os
import subprocess
import webbrowser
import base64
import hashlib
import urllib.request
import urllib.parse
from datetime import datetime, timedelta
from comandos.base import ModuloBase


class CmdsHerramientas(ModuloBase):

    def registrar(self):
        return {
            "abrir":          self.abrir,
            "start":          self.abrir,
            "notas":          self.abrir_notepad,
            "calculadora":    self.abrir_calc,
            "descargar":      self.descargar,
            "curl":           self.descargar,
            "clima":          self.clima,
            "fecha":          self.fecha,
            "hora":           self.hora,
            "calendario":     self.calendario,
            "temporizador":   self.temporizador,
            "cronometro":     self.cronometro,
            "base64":         self.codificar_b64,
            "debase64":       self.decodificar_b64,
            "hash":           self.calcular_hash,
            "calc":           self.calcular_expr,
            "moneda":         self.convertir_moneda,
            "beep":           self.beep,
            "portapapeles":   self.portapapeles,
            "pegar":          self.pegar_portapapeles,
            "captura":        self.captura_pantalla,
            "url_encode":     self.url_encode,
            "url_decode":     self.url_decode,
            "generar_pass":   self.generar_password,
            "uuid":           self.generar_uuid,
            "ip_publica":     self.ip_publica,
            "qr":             self.generar_qr,
            "eco":            self.eco,
            "repetir":        self.repetir,
        }

    def ayuda(self):
        return {
            "Herramientas & Productividad": {
                "abrir <ruta|url>":     "Abrir archivo, carpeta o URL",
                "notas":                "Abrir Bloc de notas",
                "calculadora":          "Abrir calculadora de Windows",
                "descargar <url>":      "Descargar archivo de internet",
                "clima [ciudad]":       "Ver el clima actual",
                "fecha":                "Mostrar fecha actual",
                "hora":                 "Mostrar hora actual",
                "calendario":           "Mostrar calendario del mes",
                "temporizador <seg>":   "Cuenta regresiva en segundos",
                "cronometro":           "Iniciar cronómetro",
                "base64 <texto>":       "Codificar texto en Base64",
                "debase64 <b64>":       "Decodificar texto Base64",
                "hash <texto>":         "Calcular SHA-256 de texto",
                "calc <expresion>":     "Calcular expresión matemática",
                "moneda <cant> <de> <a>": "Convertir monedas",
                "generar_pass [len]":   "Generar contraseña segura",
                "uuid":                 "Generar UUID aleatorio",
                "ip_publica":           "Ver IP pública del equipo",
                "url_encode <texto>":   "Codificar URL",
                "url_decode <texto>":   "Decodificar URL",
                "portapapeles <texto>": "Copiar texto al portapapeles",
                "pegar":                "Ver contenido del portapapeles",
                "captura":              "Tomar captura de pantalla",
                "eco <texto>":          "Mostrar texto en pantalla",
                "beep":                 "Emitir sonido de aviso",
            }
        }

    # ── Implementaciones ───────────────────────────────────────────────────────

    def abrir(self, a):
        if not a:
            self._err("Uso: abrir <ruta o URL>")
            return
        objetivo = " ".join(a)
        if objetivo.startswith("http"):
            webbrowser.open(objetivo)
            self._ok(f"Abriendo navegador: {objetivo}")
        else:
            try:
                if os.name == "nt":
                    os.startfile(objetivo)
                else:
                    subprocess.Popen(["xdg-open", objetivo])
                self._ok(f"Abriendo: {objetivo}")
            except Exception as e:
                self._err(str(e))

    def abrir_notepad(self, a):
        try:
            if a:
                subprocess.Popen(["notepad", " ".join(a)])
            else:
                subprocess.Popen(["notepad"])
        except Exception as e:
            self._err(str(e))

    def abrir_calc(self, a):
        try:
            subprocess.Popen(["calc"] if os.name == "nt" else ["gnome-calculator"])
        except Exception as e:
            self._err(str(e))

    def descargar(self, a):
        if not a:
            self._err("Uso: descargar <URL> [nombre_archivo]")
            return
        url = a[0]
        nombre = a[1] if len(a) > 1 else os.path.basename(urllib.parse.urlparse(url).path) or "descarga"
        self._info(f"Descargando: {url}")
        self._run(["curl", "-L", "-o", nombre, url])

    def clima(self, a):
        ciudad = "+".join(a) if a else ""
        url = f"wttr.in/{ciudad}?format=v2" if ciudad else "wttr.in?format=v2"
        self._run(["curl", "-s", url])

    def fecha(self, a):
        ahora = datetime.now()
        dias  = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
        meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio",
                 "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
        self._info(f"{dias[ahora.weekday()]}, {ahora.day} de {meses[ahora.month-1]} de {ahora.year}")

    def hora(self, a):
        self._info(datetime.now().strftime("🕐 %H:%M:%S"))

    def calendario(self, a):
        import calendar
        ahora = datetime.now()
        mes = int(a[0]) if a else ahora.month
        año = int(a[1]) if len(a) > 1 else ahora.year
        self._escribir(calendar.TextCalendar(calendar.MONDAY).formatmonth(año, mes), "info")

    def temporizador(self, a):
        if not a or not a[0].isdigit():
            self._err("Uso: temporizador <segundos>")
            return
        secs = int(a[0])
        self._info(f"⏱ Temporizador: {secs}s")
        if self._ui:
            self._ui.iniciar_temporizador(secs)

    def cronometro(self, a):
        self._info(f"⏱ Cronómetro iniciado: {datetime.now().strftime('%H:%M:%S')}")
        if self._ui:
            self._ui.iniciar_cronometro()

    def codificar_b64(self, a):
        if not a:
            self._err("Uso: base64 <texto>")
            return
        texto = " ".join(a)
        resultado = base64.b64encode(texto.encode()).decode()
        self._info(f"Base64: {resultado}")

    def decodificar_b64(self, a):
        if not a:
            self._err("Uso: debase64 <texto_base64>")
            return
        try:
            resultado = base64.b64decode(" ".join(a)).decode()
            self._info(f"Decodificado: {resultado}")
        except Exception as e:
            self._err(f"Base64 inválido: {e}")

    def calcular_hash(self, a):
        if not a:
            self._err("Uso: hash <texto> [md5|sha1|sha256|sha512]")
            return
        algo  = a[-1].lower() if a[-1].lower() in ("md5", "sha1", "sha256", "sha512") else "sha256"
        texto = " ".join(a[:-1] if algo in ("md5", "sha1", "sha256", "sha512") else a)
        h = hashlib.new(algo, texto.encode()).hexdigest()
        self._info(f"{algo.upper()}: {h}")

    def calcular_expr(self, a):
        if not a:
            self._err("Uso: calc <expresión>  ej: calc 2+2*3")
            return
        expr = " ".join(a)
        # Sólo caracteres seguros
        permitidos = set("0123456789+-*/()., ")
        if not all(c in permitidos for c in expr):
            self._err("Expresión contiene caracteres no permitidos.")
            return
        try:
            resultado = eval(expr, {"__builtins__": {}})
            self._ok(f"{expr} = {resultado}")
        except Exception as e:
            self._err(f"Error en expresión: {e}")

    def convertir_moneda(self, a):
        if len(a) < 3:
            self._err("Uso: moneda <cantidad> <DE> <A>  ej: moneda 100 USD GTQ")
            return
        cantidad, de_moneda, a_moneda = a[0], a[1].upper(), a[2].upper()
        url = f"https://rate.sx/{cantidad}{de_moneda}@{a_moneda}"
        self._run(["curl", "-s", url])

    def generar_password(self, a):
        import secrets
        import string
        longitud = int(a[0]) if a and a[0].isdigit() else 16
        alfabeto = string.ascii_letters + string.digits + "!@#$%^&*"
        pwd = "".join(secrets.choice(alfabeto) for _ in range(longitud))
        self._ok(f"Contraseña ({longitud} chars): {pwd}")

    def generar_uuid(self, a):
        import uuid
        self._info(str(uuid.uuid4()))

    def ip_publica(self, a):
        self._run(["curl", "-s", "https://api.ipify.org"])

    def url_encode(self, a):
        if not a:
            self._err("Uso: url_encode <texto>")
            return
        self._info(urllib.parse.quote(" ".join(a)))

    def url_decode(self, a):
        if not a:
            self._err("Uso: url_decode <texto_codificado>")
            return
        self._info(urllib.parse.unquote(" ".join(a)))

    def portapapeles(self, a):
        if not a:
            self._err("Uso: portapapeles <texto>")
            return
        texto = " ".join(a)
        try:
            if os.name == "nt":
                subprocess.run(["clip"], input=texto.encode(), check=True)
            else:
                subprocess.run(["xclip", "-selection", "clipboard"],
                               input=texto.encode(), check=True)
            self._ok("Copiado al portapapeles.")
        except Exception as e:
            self._err(str(e))

    def pegar_portapapeles(self, a):
        try:
            if os.name == "nt":
                out, _ = self._run_sync(["powershell", "-command", "Get-Clipboard"])
                self._escribir(out, "normal")
            else:
                out, _ = self._run_sync(["xclip", "-selection", "clipboard", "-o"])
                self._escribir(out, "normal")
        except Exception as e:
            self._err(str(e))

    def captura_pantalla(self, a):
        nombre = a[0] if a else f"captura_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        if os.name == "nt":
            script = (
                f"Add-Type -AssemblyName System.Windows.Forms;"
                f"[System.Windows.Forms.Screen]::PrimaryScreen | ForEach-Object {{"
                f"$bmp = New-Object System.Drawing.Bitmap($_.Bounds.Width, $_.Bounds.Height);"
                f"$g = [System.Drawing.Graphics]::FromImage($bmp);"
                f"$g.CopyFromScreen($_.Bounds.Location, [System.Drawing.Point]::Empty, $_.Bounds.Size);"
                f"$bmp.Save('{nombre}') }}"
            )
            self._run(["powershell", "-Command", script])
        else:
            self._run(["scrot", nombre])
        self._ok(f"Captura guardada: {nombre}")

    def generar_qr(self, a):
        if not a:
            self._err("Uso: qr <texto_o_url>")
            return
        texto = urllib.parse.quote(" ".join(a))
        url = f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={texto}"
        webbrowser.open(url)
        self._ok(f"QR generado (abierto en navegador)")

    def beep(self, a):
        if self._ui:
            self._ui.root.bell()
        else:
            print("\a", end="", flush=True)

    def eco(self, a):
        self._escribir(" ".join(a), "normal")

    def repetir(self, a):
        if len(a) < 2 or not a[0].isdigit():
            self._err("Uso: repetir <veces> <comando>")
            return
        n = int(a[0])
        cmd = " ".join(a[1:])
        for _ in range(n):
            self._escribir(cmd, "normal")
