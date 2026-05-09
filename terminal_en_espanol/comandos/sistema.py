"""
Módulo: Sistema y Procesos
Comandos: sistema, procesos, detener, memoria, disco, servicios,
          apagar, reiniciar, variables, drivers, usuario, uptime,
          batería, cpu, gpu, temp, registro, evento
"""

import os
import platform
from datetime import datetime
from comandos.base import ModuloBase


class CmdsSistema(ModuloBase):

    def registrar(self):
        return {
            "sistema":       self.info_sistema,
            "sysinfo":       self.info_sistema,
            "procesos":      self.listar_procesos,
            "ps":            self.listar_procesos,
            "detener":       self.detener_proceso,
            "kill":          self.detener_proceso,
            "memoria":       self.info_memoria,
            "ram":           self.info_memoria,
            "disco":         self.info_disco,
            "df":            self.info_disco,
            "servicios":     self.listar_servicios,
            "apagar":        self.apagar,
            "reiniciar_pc":  self.reiniciar_pc,
            "suspender":     self.suspender,
            "cancelar_apagado": self.cancelar_apagado,
            "variables":     self.variables_entorno,
            "env":           self.variables_entorno,
            "var":           self.mostrar_variable,
            "drivers":       self.listar_drivers,
            "usuario":       self.info_usuario,
            "whoami":        self.info_usuario,
            "uptime":        self.tiempo_activo,
            "cpu":           self.info_cpu,
            "bateria":       self.info_bateria,
            "registro":      self.buscar_registro,
            "eventos":       self.ver_eventos,
            "tareas_prog":   self.tareas_programadas,
            "verificar_disco": self.verificar_disco,
            "temperatura":   self.temperatura,
            "quiensoy":      self.quiensoy,
            "grupos":        self.grupos_usuario,
            "pantalla":      self.info_pantalla,
        }

    def ayuda(self):
        return {
            "Sistema & Procesos": {
                "sistema":           "Información completa del sistema",
                "procesos":          "Listar procesos activos",
                "detener <pid|nom>": "Terminar proceso por PID o nombre",
                "memoria":           "Uso de RAM",
                "disco":             "Espacio en discos",
                "servicios":         "Listar servicios de Windows",
                "cpu":               "Información del procesador",
                "bateria":           "Estado de la batería",
                "uptime":            "Tiempo activo del sistema",
                "usuario":           "Información del usuario actual",
                "variables":         "Variables de entorno",
                "var <NOMBRE>":      "Ver valor de variable específica",
                "apagar [mins]":     "Apagar el equipo (default: 1 min)",
                "reiniciar_pc":      "Reiniciar el equipo",
                "suspender":         "Poner en suspensión",
                "cancelar_apagado":  "Cancelar apagado/reinicio programado",
                "verificar_disco":   "Verificar errores en disco",
                "tareas_prog":       "Ver tareas programadas",
                "eventos":           "Ver log de eventos recientes",
                "pantalla":          "Información de pantalla/resolución",
            }
        }

    # ── Implementaciones ───────────────────────────────────────────────────────

    def info_sistema(self, a):
        self._run(["systeminfo"])

    def listar_procesos(self, a):
        if a:
            # Filtrar por nombre
            self._run(["tasklist", "/fi", f"imagename eq {a[0]}"] if os.name == "nt"
                      else ["pgrep", "-a", a[0]])
        else:
            self._run(["tasklist"] if os.name == "nt" else ["ps", "aux"])

    def detener_proceso(self, a):
        if not a:
            self._err("Uso: detener <PID o nombre_proceso>")
            return
        if a[0].isdigit():
            self._run(["taskkill", "/F", "/PID", a[0]] if os.name == "nt"
                      else ["kill", "-9", a[0]])
        else:
            self._run(["taskkill", "/F", "/IM", a[0]] if os.name == "nt"
                      else ["pkill", "-f", a[0]])
        self._info(f"Señal de terminación enviada a: {a[0]}")

    def info_memoria(self, a):
        self._run(["wmic", "OS", "get",
                   "FreePhysicalMemory,TotalVisibleMemorySize", "/Value"]
                  if os.name == "nt" else ["free", "-h"])

    def info_disco(self, a):
        self._run(["wmic", "logicaldisk", "get",
                   "name,size,freespace,filesystem"]
                  if os.name == "nt" else ["df", "-h"])

    def listar_servicios(self, a):
        if a:
            self._run(["sc", "query", a[0]])
        else:
            self._run(["sc", "query", "type=", "all", "state=", "all"]
                      if os.name == "nt" else ["systemctl", "list-units"])

    def apagar(self, a):
        mins = int(a[0]) if a and a[0].isdigit() else 1
        secs = mins * 60
        self._warn(f"⚠ El equipo se apagará en {mins} minuto(s). Usa 'cancelar_apagado' para abortar.")
        self._run(["shutdown", "/s", "/t", str(secs)] if os.name == "nt"
                  else ["shutdown", "-h", f"+{mins}"])

    def reiniciar_pc(self, a):
        self._warn("⚠ Reiniciando el equipo en 60 segundos...")
        self._run(["shutdown", "/r", "/t", "60"] if os.name == "nt"
                  else ["shutdown", "-r", "+1"])

    def suspender(self, a):
        self._run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"]
                  if os.name == "nt" else ["systemctl", "suspend"])

    def cancelar_apagado(self, a):
        self._run(["shutdown", "/a"] if os.name == "nt" else ["shutdown", "-c"])
        self._ok("Apagado/reinicio cancelado.")

    def variables_entorno(self, a):
        self._run(["set"] if os.name == "nt" else ["env"])

    def mostrar_variable(self, a):
        if not a:
            self._err("Uso: var <NOMBRE_VARIABLE>")
            return
        valor = os.environ.get(a[0].upper(), os.environ.get(a[0]))
        if valor:
            self._info(f"{a[0]} = {valor}")
        else:
            self._err(f"Variable no encontrada: {a[0]}")

    def listar_drivers(self, a):
        self._run(["driverquery", "/v"] if os.name == "nt" else ["lsmod"])

    def info_usuario(self, a):
        self._run(["net", "user", os.environ.get("USERNAME", "")] if os.name == "nt"
                  else ["id"])

    def tiempo_activo(self, a):
        self._run(["net", "stats", "srv"] if os.name == "nt"
                  else ["uptime"])

    def info_cpu(self, a):
        self._run(["wmic", "cpu", "get",
                   "Name,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed", "/Value"]
                  if os.name == "nt" else ["lscpu"])

    def info_bateria(self, a):
        self._run(["wmic", "path", "Win32_Battery", "get",
                   "EstimatedChargeRemaining,BatteryStatus", "/Value"]
                  if os.name == "nt" else ["cat", "/sys/class/power_supply/BAT0/capacity"])

    def buscar_registro(self, a):
        if not a:
            self._err("Uso: registro <clave>")
            return
        self._run(["reg", "query", a[0]] + a[1:])

    def ver_eventos(self, a):
        n = a[0] if a else "20"
        self._run(["wevtutil", "qe", "System", f"/c:{n}", "/rd:true", "/f:text"]
                  if os.name == "nt" else ["journalctl", "-n", n])

    def tareas_programadas(self, a):
        self._run(["schtasks", "/query", "/fo", "LIST"] if os.name == "nt"
                  else ["crontab", "-l"])

    def verificar_disco(self, a):
        disco = a[0] if a else "C:"
        self._info(f"Verificando disco {disco}... (puede tardar)")
        self._run(["chkdsk", disco])

    def temperatura(self, a):
        self._run(["wmic", "/namespace:\\\\root\\wmi", "path",
                   "MSAcpi_ThermalZoneTemperature", "get", "CurrentTemperature", "/Value"]
                  if os.name == "nt" else ["sensors"])

    def quiensoy(self, a):
        self._run(["whoami", "/all"] if os.name == "nt" else ["whoami"])

    def grupos_usuario(self, a):
        self._run(["whoami", "/groups"] if os.name == "nt" else ["groups"])

    def info_pantalla(self, a):
        self._run(["wmic", "path", "Win32_VideoController",
                   "get", "Name,CurrentHorizontalResolution,CurrentVerticalResolution", "/Value"]
                  if os.name == "nt" else ["xrandr"])
