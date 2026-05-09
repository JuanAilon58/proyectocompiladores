"""
Módulo: Gestión de Archivos y Carpetas
Comandos: dir, cambiar, crear_carpeta, eliminar, copiar, mover,
          renombrar, leer, arbol, ver_ocultos, comparar, ordenar,
          buscar, atributos, permisos, encriptar, tamaño, duplicar
"""

import os
import shutil
from comandos.base import ModuloBase


class CmdsArchivos(ModuloBase):

    def registrar(self):
        return {
            "dir":            self.listar,
            "ls":             self.listar,
            "cambiar":        self.cambiar_dir,
            "cd":             self.cambiar_dir,
            "crear_carpeta":  self.crear_carpeta,
            "mkdir":          self.crear_carpeta,
            "eliminar_carpeta": self.eliminar_carpeta,
            "rmdir":          self.eliminar_carpeta,
            "eliminar":       self.eliminar,
            "del":            self.eliminar,
            "copiar":         self.copiar,
            "mover":          self.mover,
            "renombrar":      self.renombrar,
            "leer":           self.leer,
            "cat":            self.leer,
            "arbol":          self.arbol,
            "tree":           self.arbol,
            "ver_ocultos":    self.ver_ocultos,
            "comparar":       self.comparar,
            "buscar":         self.buscar,
            "atributos":      self.atributos,
            "permisos":       self.permisos,
            "encriptar":      self.encriptar,
            "tamaño":         self.tamanio,
            "duplicar":       self.duplicar,
            "inicio":         self.ir_inicio,
            "escritorio":     self.ir_escritorio,
            "documentos":     self.ir_documentos,
            "descargas":      self.ir_descargas,
            "ruta":           self.mostrar_ruta,
            "pwd":            self.mostrar_ruta,
            "crear_archivo":  self.crear_archivo,
            "touch":          self.crear_archivo,
            "contar":         self.contar_lineas,
            "extension":      self.cambiar_extension,
            "zip":            self.comprimir,
            "deszip":         self.descomprimir,
        }

    def ayuda(self):
        return {
            "Archivos & Carpetas": {
                "dir [ruta]":             "Listar contenido del directorio",
                "cambiar <ruta>":         "Cambiar directorio actual",
                "crear_carpeta <nombre>": "Crear nueva carpeta",
                "eliminar <archivo>":     "Eliminar archivo",
                "eliminar_carpeta <dir>": "Eliminar carpeta y su contenido",
                "copiar <orig> <dest>":   "Copiar archivo o carpeta",
                "mover <orig> <dest>":    "Mover archivo o carpeta",
                "renombrar <old> <new>":  "Renombrar archivo o carpeta",
                "leer <archivo>":         "Mostrar contenido de archivo",
                "arbol":                  "Mostrar árbol de directorios",
                "ver_ocultos":            "Mostrar archivos ocultos",
                "buscar <texto> <arch>":  "Buscar texto en archivo",
                "tamaño <ruta>":          "Ver tamaño de archivo o carpeta",
                "duplicar <arch>":        "Crear copia con sufijo _copia",
                "inicio":                 "Ir al directorio home",
                "escritorio":             "Ir al Escritorio",
                "documentos":             "Ir a Documentos",
                "descargas":              "Ir a Descargas",
                "ruta":                   "Mostrar ruta actual",
                "crear_archivo <nombre>": "Crear archivo vacío",
                "contar <archivo>":       "Contar líneas de un archivo",
                "zip <dest> <orig>":      "Comprimir en .zip",
                "deszip <zip> [dest]":    "Descomprimir .zip",
            }
        }

    # ── Implementaciones ───────────────────────────────────────────────────────

    def listar(self, a):
        ruta = a[0] if a else "."
        self._run(["dir", "/w", ruta] if os.name == "nt" else ["ls", "-la", ruta])

    def cambiar_dir(self, a):
        if not a:
            self._info(self._get_dir())
            return
        ruta = os.path.abspath(os.path.join(self._get_dir(), " ".join(a)))
        if os.path.isdir(ruta):
            os.chdir(ruta)
            self._set_dir(ruta)
            self._ok(f"→ {ruta}")
        else:
            self._err(f"Carpeta no encontrada: {ruta}")

    def crear_carpeta(self, a):
        if not a:
            self._err("Uso: crear_carpeta <nombre>")
            return
        ruta = os.path.join(self._get_dir(), " ".join(a))
        try:
            os.makedirs(ruta, exist_ok=True)
            self._ok(f"Carpeta creada: {ruta}")
        except OSError as e:
            self._err(str(e))

    def eliminar_carpeta(self, a):
        if not a:
            self._err("Uso: eliminar_carpeta <nombre>")
            return
        self._run(["rmdir", "/s", "/q"] + a if os.name == "nt" else ["rm", "-rf"] + a)

    def eliminar(self, a):
        if not a:
            self._err("Uso: eliminar <archivo>")
            return
        ruta = os.path.join(self._get_dir(), a[0])
        try:
            if os.path.isfile(ruta):
                os.remove(ruta)
                self._ok(f"Eliminado: {ruta}")
            else:
                self._err(f"Archivo no encontrado: {ruta}")
        except OSError as e:
            self._err(str(e))

    def copiar(self, a):
        if len(a) < 2:
            self._err("Uso: copiar <origen> <destino>")
            return
        origen = os.path.join(self._get_dir(), a[0])
        destino = os.path.join(self._get_dir(), a[1])
        try:
            if os.path.isdir(origen):
                shutil.copytree(origen, destino)
            else:
                shutil.copy2(origen, destino)
            self._ok(f"Copiado: {origen} → {destino}")
        except Exception as e:
            self._err(str(e))

    def mover(self, a):
        if len(a) < 2:
            self._err("Uso: mover <origen> <destino>")
            return
        origen  = os.path.join(self._get_dir(), a[0])
        destino = os.path.join(self._get_dir(), a[1])
        try:
            shutil.move(origen, destino)
            self._ok(f"Movido: {origen} → {destino}")
        except Exception as e:
            self._err(str(e))

    def renombrar(self, a):
        if len(a) < 2:
            self._err("Uso: renombrar <actual> <nuevo>")
            return
        src = os.path.join(self._get_dir(), a[0])
        dst = os.path.join(self._get_dir(), a[1])
        try:
            os.rename(src, dst)
            self._ok(f"Renombrado: {a[0]} → {a[1]}")
        except Exception as e:
            self._err(str(e))

    def leer(self, a):
        if not a:
            self._err("Uso: leer <archivo>")
            return
        ruta = os.path.join(self._get_dir(), a[0])
        try:
            with open(ruta, "r", encoding="utf-8", errors="replace") as f:
                contenido = f.read()
            lineas = contenido.count("\n")
            self._info(f"── {a[0]} ({lineas} líneas) ──")
            self._escribir(contenido, "normal")
        except FileNotFoundError:
            self._err(f"Archivo no encontrado: {ruta}")
        except Exception as e:
            self._err(str(e))

    def arbol(self, a):
        self._run(["tree"] + a if os.name == "nt" else ["find", ".", "-print"])

    def ver_ocultos(self, a):
        self._run(["dir", "/a"] + a if os.name == "nt" else ["ls", "-la"])

    def comparar(self, a):
        if len(a) < 2:
            self._err("Uso: comparar <arch1> <arch2>")
            return
        self._run(["fc"] + a if os.name == "nt" else ["diff"] + a)

    def buscar(self, a):
        if not a:
            self._err("Uso: buscar <texto> [archivo_o_directorio]")
            return
        if len(a) == 1:
            # Buscar en directorio actual
            self._run(["dir", "/s", "/b", f"*{a[0]}*"] if os.name == "nt"
                      else ["find", ".", "-name", f"*{a[0]}*"])
        else:
            # Buscar texto dentro de archivos
            self._run(["findstr", "/s", f'"{a[0]}"', a[1]] if os.name == "nt"
                      else ["grep", "-r", a[0], a[1]])

    def atributos(self, a):
        self._run(["attrib"] + a if a else ["attrib"])

    def permisos(self, a):
        self._run(["icacls"] + a if a else ["icacls", "."])

    def encriptar(self, a):
        self._run(["cipher"] + a if a else ["cipher"])

    def tamanio(self, a):
        ruta = os.path.join(self._get_dir(), a[0]) if a else self._get_dir()
        try:
            if os.path.isfile(ruta):
                tam = os.path.getsize(ruta)
                self._info(f"Tamaño: {self._fmt_bytes(tam)}")
            elif os.path.isdir(ruta):
                total = sum(
                    os.path.getsize(os.path.join(dp, f))
                    for dp, _, fs in os.walk(ruta)
                    for f in fs
                )
                self._info(f"Tamaño total: {self._fmt_bytes(total)}")
            else:
                self._err("Ruta no encontrada.")
        except Exception as e:
            self._err(str(e))

    def duplicar(self, a):
        if not a:
            self._err("Uso: duplicar <archivo>")
            return
        origen = os.path.join(self._get_dir(), a[0])
        base, ext = os.path.splitext(origen)
        destino = f"{base}_copia{ext}"
        i = 2
        while os.path.exists(destino):
            destino = f"{base}_copia{i}{ext}"
            i += 1
        try:
            shutil.copy2(origen, destino)
            self._ok(f"Copia creada: {os.path.basename(destino)}")
        except Exception as e:
            self._err(str(e))

    def ir_inicio(self, a):
        self.cambiar_dir([os.path.expanduser("~")])

    def ir_escritorio(self, a):
        self.cambiar_dir([os.path.join(os.path.expanduser("~"), "Desktop")])

    def ir_documentos(self, a):
        self.cambiar_dir([os.path.join(os.path.expanduser("~"), "Documents")])

    def ir_descargas(self, a):
        self.cambiar_dir([os.path.join(os.path.expanduser("~"), "Downloads")])

    def mostrar_ruta(self, a):
        self._info(self._get_dir())

    def crear_archivo(self, a):
        if not a:
            self._err("Uso: crear_archivo <nombre>")
            return
        ruta = os.path.join(self._get_dir(), a[0])
        try:
            open(ruta, "a").close()
            self._ok(f"Archivo creado: {a[0]}")
        except Exception as e:
            self._err(str(e))

    def contar_lineas(self, a):
        if not a:
            self._err("Uso: contar <archivo>")
            return
        ruta = os.path.join(self._get_dir(), a[0])
        try:
            with open(ruta, "r", encoding="utf-8", errors="replace") as f:
                lineas = sum(1 for _ in f)
            self._info(f"{a[0]}: {lineas} líneas")
        except Exception as e:
            self._err(str(e))

    def cambiar_extension(self, a):
        if len(a) < 2:
            self._err("Uso: extension <archivo> <nueva_extension>")
            return
        src = os.path.join(self._get_dir(), a[0])
        base = os.path.splitext(src)[0]
        ext  = a[1] if a[1].startswith(".") else f".{a[1]}"
        dst  = base + ext
        try:
            os.rename(src, dst)
            self._ok(f"Extensión cambiada: {os.path.basename(dst)}")
        except Exception as e:
            self._err(str(e))

    def comprimir(self, a):
        if len(a) < 2:
            self._err("Uso: zip <nombre_zip> <archivo_o_carpeta>")
            return
        import zipfile
        dest = a[0] if a[0].endswith(".zip") else a[0] + ".zip"
        origen = os.path.join(self._get_dir(), a[1])
        try:
            with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as zf:
                if os.path.isfile(origen):
                    zf.write(origen, os.path.basename(origen))
                else:
                    for root, _, files in os.walk(origen):
                        for f in files:
                            fp = os.path.join(root, f)
                            zf.write(fp, os.path.relpath(fp, os.path.dirname(origen)))
            self._ok(f"Comprimido: {dest}")
        except Exception as e:
            self._err(str(e))

    def descomprimir(self, a):
        if not a:
            self._err("Uso: deszip <archivo.zip> [destino]")
            return
        import zipfile
        src  = os.path.join(self._get_dir(), a[0])
        dest = a[1] if len(a) > 1 else self._get_dir()
        try:
            with zipfile.ZipFile(src, "r") as zf:
                zf.extractall(dest)
            self._ok(f"Descomprimido en: {dest}")
        except Exception as e:
            self._err(str(e))

    # ── Utilidades ─────────────────────────────────────────────────────────────
    @staticmethod
    def _fmt_bytes(n: int) -> str:
        for u in ["B", "KB", "MB", "GB", "TB"]:
            if n < 1024:
                return f"{n:.1f} {u}"
            n /= 1024
        return f"{n:.1f} PB"
