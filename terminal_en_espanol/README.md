# Terminal Pro en Español 🖥️

Terminal de Windows completamente en español, con GUI profesional,
múltiples pestañas, temas, autocompletado y más de 100 comandos.

## Requisitos
- Python 3.10+
- tkinter (incluido con Python en Windows)
- No requiere dependencias externas

## Ejecución
```bash
python main.py
```

## Estructura del Proyecto
```
terminal_pro/
│
├── main.py                    # Punto de entrada
│
├── core/                      # Núcleo del sistema
│   ├── config.py              # Configuración, temas y constantes
│   ├── ejecutor.py            # Motor de ejecución (no bloqueante)
│   ├── sesion.py              # Historial, aliases y preferencias
│   └── despachador.py         # Enrutador de comandos
│
├── comandos/                  # Módulos de comandos
│   ├── base.py                # Clase base para módulos
│   ├── archivos.py            # Gestión de archivos y carpetas
│   ├── sistema.py             # Procesos y sistema operativo
│   ├── red.py                 # Red y conectividad
│   ├── herram.py              # Herramientas y productividad
│   ├── terminal.py            # Configuración de la terminal
│   └── texto.py               # Procesamiento de texto
│
└── ui/
    └── ventana_principal.py   # GUI principal con pestañas
```

## Características Principales
- ✅ **No bloquea la GUI** — comandos lentos corren en hilos
- ✅ **Colores por tipo** — errores (rojo), info (azul), éxito (verde)
- ✅ **Múltiples pestañas** — Ctrl+T para nueva, Ctrl+W para cerrar
- ✅ **Historial persistente** — guardado entre sesiones (↑ ↓)
- ✅ **Aliases persistentes** — guardados entre sesiones
- ✅ **Autocompletado** — Tab completa comandos y rutas
- ✅ **5 temas** — oscuro, matrix, retro, claro, ciberpunk
- ✅ **Ctrl+C** — interrumpir proceso activo
- ✅ **100+ comandos** en español

## Comandos Destacados

### Archivos
| Comando | Descripción |
|---------|-------------|
| `dir` | Listar archivos |
| `cambiar <ruta>` | Cambiar directorio |
| `copiar <orig> <dest>` | Copiar archivo/carpeta |
| `tamaño <ruta>` | Ver tamaño |
| `zip <dest> <orig>` | Comprimir en .zip |
| `escritorio` | Ir al Escritorio |

### Sistema
| Comando | Descripción |
|---------|-------------|
| `procesos [nombre]` | Listar procesos |
| `detener <pid>` | Matar proceso |
| `cpu` | Info del procesador |
| `memoria` | Uso de RAM |
| `bateria` | Estado de batería |

### Red
| Comando | Descripción |
|---------|-------------|
| `wifi_pass <ssid>` | Ver contraseña WiFi |
| `test_web <url>` | Probar conectividad |
| `flush_dns` | Limpiar caché DNS |
| `ip_publica` | Ver IP pública |

### Herramientas
| Comando | Descripción |
|---------|-------------|
| `calc 2+2*3` | Calculadora |
| `hash <texto>` | SHA-256 del texto |
| `generar_pass 20` | Contraseña segura |
| `base64 <texto>` | Codificar en Base64 |
| `temporizador 60` | Cuenta regresiva |
| `clima [ciudad]` | Ver el clima |

### Texto
| Comando | Descripción |
|---------|-------------|
| `grep <patron> <arch>` | Buscar con regex |
| `reemplazar <old> <new> <f>` | Reemplazar texto |
| `estadisticas <arch>` | Stats detalladas |
| `extraer_emails <arch>` | Extraer emails |
| `json_format <arch>` | Formatear JSON |

### Terminal
| Comando | Descripción |
|---------|-------------|
| `tema matrix` | Cambiar tema |
| `fuente 14` | Tamaño de fuente |
| `alias gs git status` | Crear alias |
| `historial 20` | Ver historial |

## Datos Persistentes
Los datos se guardan en `~/.terminal_pro/`:
- `historial.json` — historial de comandos
- `aliases.json`   — aliases definidos
- `preferencias.json` — tema, fuente, etc.
