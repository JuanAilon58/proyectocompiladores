"""
Módulo: Procesamiento de Texto
Comandos: buscar_en, reemplazar, mayusculas, minusculas,
          contar_palabras, invertir, ordenar_lineas, grep,
          head, tail, wc, diff, estadisticas
"""

import os
import re
from comandos.base import ModuloBase


class CmdsTexto(ModuloBase):

    def registrar(self):
        return {
            "buscar_en":       self.buscar_en,
            "grep":            self.grep,
            "reemplazar":      self.reemplazar,
            "mayusculas":      self.mayusculas,
            "minusculas":      self.minusculas,
            "contar_palabras": self.contar_palabras,
            "wc":              self.contar_palabras,
            "invertir":        self.invertir_texto,
            "ordenar_lineas":  self.ordenar_lineas,
            "sort":            self.ordenar_lineas,
            "cabecera":        self.cabecera,
            "head":            self.cabecera,
            "cola":            self.cola,
            "tail":            self.cola,
            "estadisticas":    self.estadisticas_archivo,
            "unir_archivos":   self.unir_archivos,
            "separar":         self.separar_csv,
            "json_format":     self.formatear_json,
            "extraer_emails":  self.extraer_emails,
            "extraer_urls":    self.extraer_urls,
            "linea":           self.ver_linea,
            "escribir_en":     self.escribir_en_archivo,
            "agregar_a":       self.agregar_a_archivo,
        }

    def ayuda(self):
        return {
            "Procesamiento de Texto": {
                "buscar_en <texto> <arch>":   "Buscar texto en archivo",
                "grep <patron> <archivo>":    "Buscar con expresión regular",
                "reemplazar <old> <new> <f>": "Reemplazar texto en archivo",
                "mayusculas <archivo>":       "Convertir archivo a mayúsculas",
                "minusculas <archivo>":       "Convertir archivo a minúsculas",
                "contar_palabras <archivo>":  "Contar líneas, palabras y chars",
                "invertir <archivo>":         "Invertir orden de líneas",
                "ordenar_lineas <archivo>":   "Ordenar líneas alfabéticamente",
                "cabecera <n> <archivo>":     "Ver primeras N líneas",
                "cola <n> <archivo>":         "Ver últimas N líneas",
                "estadisticas <archivo>":     "Estadísticas detalladas del archivo",
                "json_format <archivo>":      "Formatear archivo JSON",
                "extraer_emails <archivo>":   "Extraer emails del archivo",
                "extraer_urls <archivo>":     "Extraer URLs del archivo",
                "linea <n> <archivo>":        "Ver línea específica",
                "escribir_en <arch> <texto>": "Escribir texto en archivo (sobreescribe)",
                "agregar_a <arch> <texto>":   "Agregar línea al final del archivo",
                "unir_archivos <dest> <...>": "Unir múltiples archivos en uno",
            }
        }

    # ── Utilidades internas ────────────────────────────────────────────────────

    def _leer_archivo(self, nombre: str) -> str | None:
        ruta = os.path.join(self._get_dir(), nombre)
        try:
            with open(ruta, "r", encoding="utf-8", errors="replace") as f:
                return f.read()
        except FileNotFoundError:
            self._err(f"Archivo no encontrado: {nombre}")
            return None
        except Exception as e:
            self._err(str(e))
            return None

    def _guardar_archivo(self, nombre: str, contenido: str) -> bool:
        ruta = os.path.join(self._get_dir(), nombre)
        try:
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(contenido)
            return True
        except Exception as e:
            self._err(str(e))
            return False

    # ── Implementaciones ───────────────────────────────────────────────────────

    def buscar_en(self, a):
        if len(a) < 2:
            self._err("Uso: buscar_en <texto> <archivo>")
            return
        texto, nombre = a[0], a[1]
        contenido = self._leer_archivo(nombre)
        if contenido is None:
            return
        encontradas = [(i+1, l) for i, l in enumerate(contenido.splitlines())
                       if texto.lower() in l.lower()]
        if encontradas:
            self._info(f"'{texto}' encontrado en {len(encontradas)} línea(s):")
            for n, l in encontradas:
                self._escribir(f"  L{n:4}: {l}", "normal")
        else:
            self._warn(f"'{texto}' no encontrado en {nombre}.")

    def grep(self, a):
        if len(a) < 2:
            self._err("Uso: grep <patron_regex> <archivo>")
            return
        patron, nombre = a[0], a[1]
        contenido = self._leer_archivo(nombre)
        if contenido is None:
            return
        try:
            rx = re.compile(patron, re.IGNORECASE)
            encontradas = [(i+1, l) for i, l in enumerate(contenido.splitlines())
                           if rx.search(l)]
            if encontradas:
                self._info(f"Patrón '{patron}': {len(encontradas)} coincidencias")
                for n, l in encontradas:
                    self._escribir(f"  L{n:4}: {l}", "normal")
            else:
                self._warn(f"Sin coincidencias para '{patron}'.")
        except re.error as e:
            self._err(f"Patrón regex inválido: {e}")

    def reemplazar(self, a):
        if len(a) < 3:
            self._err("Uso: reemplazar <antiguo> <nuevo> <archivo>")
            return
        viejo, nuevo, nombre = a[0], a[1], a[2]
        contenido = self._leer_archivo(nombre)
        if contenido is None:
            return
        n = contenido.count(viejo)
        if n == 0:
            self._warn(f"'{viejo}' no encontrado en {nombre}.")
            return
        nuevo_contenido = contenido.replace(viejo, nuevo)
        if self._guardar_archivo(nombre, nuevo_contenido):
            self._ok(f"{n} reemplazo(s) realizados en {nombre}.")

    def mayusculas(self, a):
        if not a:
            self._err("Uso: mayusculas <archivo>")
            return
        contenido = self._leer_archivo(a[0])
        if contenido and self._guardar_archivo(a[0], contenido.upper()):
            self._ok(f"Convertido a mayúsculas: {a[0]}")

    def minusculas(self, a):
        if not a:
            self._err("Uso: minusculas <archivo>")
            return
        contenido = self._leer_archivo(a[0])
        if contenido and self._guardar_archivo(a[0], contenido.lower()):
            self._ok(f"Convertido a minúsculas: {a[0]}")

    def contar_palabras(self, a):
        if not a:
            self._err("Uso: contar_palabras <archivo>")
            return
        contenido = self._leer_archivo(a[0])
        if contenido is None:
            return
        lineas   = len(contenido.splitlines())
        palabras = len(contenido.split())
        chars    = len(contenido)
        self._info(f"{a[0]}:")
        self._escribir(f"  Líneas:   {lineas:,}", "normal")
        self._escribir(f"  Palabras: {palabras:,}", "normal")
        self._escribir(f"  Chars:    {chars:,}", "normal")

    def invertir_texto(self, a):
        if not a:
            self._err("Uso: invertir <archivo>")
            return
        contenido = self._leer_archivo(a[0])
        if contenido:
            invertido = "\n".join(reversed(contenido.splitlines()))
            if self._guardar_archivo(a[0], invertido):
                self._ok(f"Líneas invertidas en: {a[0]}")

    def ordenar_lineas(self, a):
        if not a:
            self._err("Uso: ordenar_lineas <archivo>")
            return
        reverse = "-r" in a
        nombre  = next((x for x in a if x != "-r"), None)
        if not nombre:
            return
        contenido = self._leer_archivo(nombre)
        if contenido:
            lineas = sorted(contenido.splitlines(), reverse=reverse)
            if self._guardar_archivo(nombre, "\n".join(lineas)):
                self._ok(f"Archivo ordenado: {nombre}")

    def cabecera(self, a):
        if not a:
            self._err("Uso: cabecera <n> <archivo>  ej: cabecera 10 log.txt")
            return
        n = int(a[0]) if a[0].isdigit() else 10
        nombre = a[1] if len(a) > 1 else a[0]
        contenido = self._leer_archivo(nombre)
        if contenido:
            lineas = contenido.splitlines()[:n]
            self._info(f"Primeras {n} líneas de {nombre}:")
            self._escribir("\n".join(lineas), "normal")

    def cola(self, a):
        if not a:
            self._err("Uso: cola <n> <archivo>  ej: cola 10 log.txt")
            return
        n = int(a[0]) if a[0].isdigit() else 10
        nombre = a[1] if len(a) > 1 else a[0]
        contenido = self._leer_archivo(nombre)
        if contenido:
            lineas = contenido.splitlines()[-n:]
            self._info(f"Últimas {n} líneas de {nombre}:")
            self._escribir("\n".join(lineas), "normal")

    def estadisticas_archivo(self, a):
        if not a:
            self._err("Uso: estadisticas <archivo>")
            return
        ruta = os.path.join(self._get_dir(), a[0])
        contenido = self._leer_archivo(a[0])
        if contenido is None:
            return
        lineas   = contenido.splitlines()
        palabras = contenido.split()
        self._info(f"── Estadísticas: {a[0]} ──")
        self._escribir(f"  Tamaño:              {os.path.getsize(ruta):,} bytes", "normal")
        self._escribir(f"  Total de líneas:     {len(lineas):,}", "normal")
        self._escribir(f"  Líneas no vacías:    {sum(1 for l in lineas if l.strip()):,}", "normal")
        self._escribir(f"  Total de palabras:   {len(palabras):,}", "normal")
        self._escribir(f"  Total de caracteres: {len(contenido):,}", "normal")
        if lineas:
            max_l = max(lineas, key=len)
            self._escribir(f"  Línea más larga:     {len(max_l)} chars (L{lineas.index(max_l)+1})", "normal")
        # Palabras más frecuentes
        freq: dict[str, int] = {}
        for w in palabras:
            w2 = re.sub(r"[^a-záéíóúüñ]", "", w.lower())
            if len(w2) > 3:
                freq[w2] = freq.get(w2, 0) + 1
        top5 = sorted(freq.items(), key=lambda x: x[1], reverse=True)[:5]
        if top5:
            self._escribir("  Top 5 palabras:     " + ", ".join(f"{w}({n})" for w, n in top5), "normal")

    def unir_archivos(self, a):
        if len(a) < 2:
            self._err("Uso: unir_archivos <destino> <arch1> <arch2> ...")
            return
        destino  = a[0]
        origenes = a[1:]
        contenido_total = []
        for nombre in origenes:
            c = self._leer_archivo(nombre)
            if c:
                contenido_total.append(f"# ── {nombre} ──\n{c}")
        if contenido_total and self._guardar_archivo(destino, "\n\n".join(contenido_total)):
            self._ok(f"{len(origenes)} archivos unidos en: {destino}")

    def separar_csv(self, a):
        if len(a) < 2:
            self._err("Uso: separar <archivo.csv> <columna>")
            return
        nombre, col = a[0], int(a[1])
        contenido = self._leer_archivo(nombre)
        if contenido is None:
            return
        import csv, io
        reader = csv.reader(io.StringIO(contenido))
        valores = []
        for fila in reader:
            if col - 1 < len(fila):
                valores.append(fila[col - 1])
        self._info(f"Columna {col} ({len(valores)} valores):")
        self._escribir("\n".join(valores), "normal")

    def formatear_json(self, a):
        if not a:
            self._err("Uso: json_format <archivo.json>")
            return
        import json
        contenido = self._leer_archivo(a[0])
        if contenido is None:
            return
        try:
            datos = json.loads(contenido)
            formateado = json.dumps(datos, indent=2, ensure_ascii=False)
            if self._guardar_archivo(a[0], formateado):
                self._ok(f"JSON formateado: {a[0]}")
        except json.JSONDecodeError as e:
            self._err(f"JSON inválido: {e}")

    def extraer_emails(self, a):
        if not a:
            self._err("Uso: extraer_emails <archivo>")
            return
        contenido = self._leer_archivo(a[0])
        if contenido is None:
            return
        emails = re.findall(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", contenido)
        emails = list(dict.fromkeys(emails))   # dedup
        if emails:
            self._ok(f"{len(emails)} email(s) encontrado(s):")
            for e in emails:
                self._escribir(f"  {e}", "normal")
        else:
            self._warn("No se encontraron emails.")

    def extraer_urls(self, a):
        if not a:
            self._err("Uso: extraer_urls <archivo>")
            return
        contenido = self._leer_archivo(a[0])
        if contenido is None:
            return
        urls = re.findall(r"https?://[^\s\"'<>]+", contenido)
        urls = list(dict.fromkeys(urls))
        if urls:
            self._ok(f"{len(urls)} URL(s) encontrada(s):")
            for u in urls:
                self._escribir(f"  {u}", "normal")
        else:
            self._warn("No se encontraron URLs.")

    def ver_linea(self, a):
        if len(a) < 2 or not a[0].isdigit():
            self._err("Uso: linea <numero> <archivo>")
            return
        n = int(a[0])
        contenido = self._leer_archivo(a[1])
        if contenido is None:
            return
        lineas = contenido.splitlines()
        if 1 <= n <= len(lineas):
            self._info(f"Línea {n}:")
            self._escribir(lineas[n - 1], "normal")
        else:
            self._err(f"Línea {n} fuera de rango (1–{len(lineas)}).")

    def escribir_en_archivo(self, a):
        if len(a) < 2:
            self._err("Uso: escribir_en <archivo> <texto>")
            return
        nombre  = a[0]
        texto   = " ".join(a[1:])
        ruta    = os.path.join(self._get_dir(), nombre)
        try:
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(texto + "\n")
            self._ok(f"Escrito en {nombre}.")
        except Exception as e:
            self._err(str(e))

    def agregar_a_archivo(self, a):
        if len(a) < 2:
            self._err("Uso: agregar_a <archivo> <texto>")
            return
        nombre = a[0]
        texto  = " ".join(a[1:])
        ruta   = os.path.join(self._get_dir(), nombre)
        try:
            with open(ruta, "a", encoding="utf-8") as f:
                f.write(texto + "\n")
            self._ok(f"Línea agregada a {nombre}.")
        except Exception as e:
            self._err(str(e))
