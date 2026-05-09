"""
Módulo: Red y Conectividad
Comandos: ip, ping, red, rastrear, dns, wifi, puertos,
          velocidad, mac, arp, firewall, vpn, http, proxy
"""

import os
from comandos.base import ModuloBase


class CmdsRed(ModuloBase):

    def registrar(self):
        return {
            "ip":          self.ip_config,
            "ipconfig":    self.ip_config,
            "ifconfig":    self.ip_config,
            "ping":        self.ping,
            "red":         self.conexiones,
            "netstat":     self.conexiones,
            "rastrear":    self.rastrear,
            "tracert":     self.rastrear,
            "dns":         self.dns_lookup,
            "nslookup":    self.dns_lookup,
            "wifi":        self.perfiles_wifi,
            "wifi_pass":   self.password_wifi,
            "puertos":     self.puertos_activos,
            "arp":         self.tabla_arp,
            "mac":         self.ver_mac,
            "firewall":    self.estado_firewall,
            "fw_reglas":   self.reglas_firewall,
            "compartir":   self.recursos_compartidos,
            "host":        self.resolver_host,
            "ruta_red":    self.tabla_rutas,
            "adaptadores": self.listar_adaptadores,
            "renovar_ip":  self.renovar_ip,
            "flush_dns":   self.flush_dns,
            "test_web":    self.test_web,
        }

    def ayuda(self):
        return {
            "Red & Conectividad": {
                "ip":               "Configuración de red actual",
                "ping <host>":      "Hacer ping a un host",
                "red":              "Conexiones de red activas",
                "rastrear <host>":  "Trazar ruta hasta el host",
                "dns <dominio>":    "Consultar DNS de un dominio",
                "wifi":             "Ver perfiles WiFi guardados",
                "wifi_pass <ssid>": "Ver contraseña de red WiFi",
                "puertos":          "Puertos en escucha",
                "arp":              "Tabla ARP (IP ↔ MAC local)",
                "mac":              "Ver dirección MAC",
                "firewall":         "Estado del firewall",
                "fw_reglas":        "Reglas del firewall",
                "compartir":        "Recursos compartidos en red",
                "host <dominio>":   "Resolver nombre de host",
                "ruta_red":         "Tabla de rutas de red",
                "adaptadores":      "Listar adaptadores de red",
                "renovar_ip":       "Renovar dirección IP (DHCP)",
                "flush_dns":        "Limpiar caché DNS",
                "test_web <url>":   "Probar conectividad a URL",
            }
        }

    # ── Implementaciones ───────────────────────────────────────────────────────

    def ip_config(self, a):
        if a and a[0] == "todo":
            self._run(["ipconfig", "/all"] if os.name == "nt" else ["ifconfig", "-a"])
        else:
            self._run(["ipconfig"] if os.name == "nt" else ["ip", "addr"])

    def ping(self, a):
        if not a:
            self._err("Uso: ping <host> [cantidad]")
            return
        host = a[0]
        n    = a[1] if len(a) > 1 else "4"
        self._run(["ping", "-n", n, host] if os.name == "nt"
                  else ["ping", "-c", n, host])

    def conexiones(self, a):
        flag = a[0] if a else ""
        if flag == "tcp":
            self._run(["netstat", "-an", "-p", "TCP"] if os.name == "nt"
                      else ["netstat", "-tn"])
        elif flag == "udp":
            self._run(["netstat", "-an", "-p", "UDP"] if os.name == "nt"
                      else ["netstat", "-un"])
        else:
            self._run(["netstat", "-an"] if os.name == "nt"
                      else ["netstat", "-an"])

    def rastrear(self, a):
        if not a:
            self._err("Uso: rastrear <host>")
            return
        self._run(["tracert", a[0]] if os.name == "nt"
                  else ["traceroute", a[0]])

    def dns_lookup(self, a):
        if not a:
            self._err("Uso: dns <dominio>")
            return
        self._run(["nslookup", a[0]])

    def perfiles_wifi(self, a):
        self._run(["netsh", "wlan", "show", "profiles"] if os.name == "nt"
                  else ["nmcli", "connection", "show"])

    def password_wifi(self, a):
        if not a:
            self._err("Uso: wifi_pass <nombre_red>")
            return
        ssid = " ".join(a)
        self._run(["netsh", "wlan", "show", "profile",
                   f"name={ssid}", "key=clear"] if os.name == "nt"
                  else ["nmcli", "-s", "connection", "show", ssid])

    def puertos_activos(self, a):
        self._run(["netstat", "-ano"] if os.name == "nt"
                  else ["ss", "-tlnp"])

    def tabla_arp(self, a):
        self._run(["arp", "-a"])

    def ver_mac(self, a):
        self._run(["getmac", "/v"] if os.name == "nt"
                  else ["ip", "link", "show"])

    def estado_firewall(self, a):
        self._run(["netsh", "advfirewall", "show", "allprofiles"] if os.name == "nt"
                  else ["ufw", "status"])

    def reglas_firewall(self, a):
        self._run(["netsh", "advfirewall", "firewall", "show", "rule", "name=all"]
                  if os.name == "nt" else ["iptables", "-L"])

    def recursos_compartidos(self, a):
        self._run(["net", "share"] if os.name == "nt"
                  else ["smbclient", "-L", "localhost"])

    def resolver_host(self, a):
        if not a:
            self._err("Uso: host <dominio>")
            return
        self._run(["nslookup", a[0]])

    def tabla_rutas(self, a):
        self._run(["route", "print"] if os.name == "nt"
                  else ["ip", "route"])

    def listar_adaptadores(self, a):
        self._run(["netsh", "interface", "show", "interface"] if os.name == "nt"
                  else ["ip", "link"])

    def renovar_ip(self, a):
        if os.name == "nt":
            self._info("Liberando IP...")
            self._run(["ipconfig", "/release"])
            self._info("Renovando IP...")
            self._run(["ipconfig", "/renew"])
        else:
            self._run(["dhclient", "-r"])

    def flush_dns(self, a):
        self._run(["ipconfig", "/flushdns"] if os.name == "nt"
                  else ["systemd-resolve", "--flush-caches"])
        self._ok("Caché DNS limpiada.")

    def test_web(self, a):
        url = a[0] if a else "https://www.google.com"
        self._run(["curl", "-s", "-o", "NUL", "-w",
                   "HTTP: %{http_code} | Tiempo: %{time_total}s | Tamaño: %{size_download}B",
                   url] if os.name == "nt"
                  else ["curl", "-s", "-o", "/dev/null", "-w",
                        "HTTP: %{http_code} | Tiempo: %{time_total}s",
                        url])
