# AWELA — Advanced Windows Event Log Analyzer

[![CI](https://github.com/professionalsarmientojose96-hub/Advanced_Windows_Event_Log_Analyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/professionalsarmientojose96-hub/Advanced_Windows_Event_Log_Analyzer/actions/workflows/ci.yml)
[![Reporte de demo](https://img.shields.io/badge/reporte-demo-0f766e)](https://professionalsarmientojose96-hub.github.io/Advanced_Windows_Event_Log_Analyzer/)
[![Versión](https://img.shields.io/badge/versi%C3%B3n-4.0%20LTS-0f766e)](#hoja-de-ruta)

*La wela que todo lo ve: lee el Visor de eventos para que tú no tengas que hacerlo.*

**[Ver el reporte de demo →](https://professionalsarmientojose96-hub.github.io/Advanced_Windows_Event_Log_Analyzer/)** (generado con datos sintéticos)

Herramienta en **Python** para revisar el **Visor de eventos de Windows** desde la terminal: lee los logs
System, Application y Security, filtra por nivel, fecha y Event ID, y exporta los resultados a CSV o JSON
**anonimizados** para analizarlos o compartirlos sin exponer datos del equipo.

Con `python main.py salud` además **diagnostica** el equipo: detecta pantallazos azules, apagados
inesperados, fallas de disco, del driver de video, de servicios y de aplicaciones, y explica en español
qué significa cada problema y qué hacer. Con `python main.py seguridad` busca **actividad sospechosa**:
intentos de adivinar contraseñas, accesos por Escritorio remoto, cuentas nuevas, administradores
agregados, logs borrados y servicios instalados. Y con `python main.py reporte` junta todo en un
**reporte HTML** con semáforo, gráficas y un resumen ejecutivo que se guarda como **PDF**.

Edición hermana de [AWELO](https://github.com/professionalsarmientojose96-hub/AWELO) (*A Watchful Eye on Linux Operations*), que hace lo mismo con
los registros de Linux.

Historia del proyecto: WELA 2.0 (salud) → WELA 3.0 (seguridad) → **AWELA** (reporte, tests y CI);
ver [PLAN_DE_MEJORA.md](PLAN_DE_MEJORA.md).

## La familia

| Herramienta | Plataforma | Significado | Estado |
|---|---|---|---|
| **AWELA** | **Windows** | **Advanced Windows Event Log Analyzer** | **4.0 LTS** |
| [AWELO](https://github.com/professionalsarmientojose96-hub/AWELO) | Linux | A Watchful Eye on Linux Operations | 4.0 LTS |
| PADRINO | Windows + Linux | Platform Audit, Detection & Response for Infrastructure, Nodes & Operations | Versión Pro ([ver abajo](#versión-pro-padrino)) |

Las tres comparten el motor de reglas, la anonimización y el formato de los hallazgos: un problema que
existe en ambos sistemas (apagado inesperado, servicio caído, fuerza bruta, cuenta nueva…) se llama igual
en AWELA y en AWELO.

Proyecto relacionado: [vulnerabilidades-sql](https://github.com/professionalsarmientojose96-hub/vulnerabilidades-sql),
una base local de vulnerabilidades conocidas (NVD, CISA KEV y FIRST EPSS) para analizarlas con SQL.

```
Revisando System, Application, Security — niveles: error — últimos 7 días

=== System ===
  [2026-12-03 15:31:08] ERROR       ID 7031  Service Control Manager
      El servicio NVIDIA Telemetry Container terminó inesperadamente. Esto se ha repetido 1 veces...
  … y 19 más (usa --mostrar o --exportar para verlos todos)

=== Security ===
  Sin permiso para leer este log. Abre la terminal como administrador.

=== Resumen ===
  System          21 encontrados de 711 revisados
  Application     33 encontrados de 1214 revisados
  Security     no disponible
```

## Requisitos

- Windows 10/11
- Python 3.10 o superior
- [pywin32](https://pypi.org/project/pywin32/) (se instala con el script)

La demo (`--desde-archivo datos/eventos_ejemplo.json`) y los tests funcionan en cualquier sistema,
sin Windows ni pywin32.

## Instalación

```powershell
.\scripts\Install.ps1
```

El script busca Python (lo instala con `winget` si falta) e instala las dependencias de `requirements.txt`.
No necesita permisos de administrador.

Si PowerShell bloquea el script por la política de ejecución:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\Install.ps1
```

Instalación manual:

```powershell
python -m pip install -r requirements.txt
```

## Uso

```powershell
python main.py                                    # errores de los últimos 7 días en los 3 logs
python main.py --log System --nivel error advertencia --dias 3
python main.py --id 41 6008 --dias 30             # apagados inesperados del último mes
python main.py --dias 0 --max 20000               # todo el historial (hasta 20 000 eventos por log)
python main.py --exportar csv                     # guarda en salidas/, anonimizado
python main.py --help                             # todas las opciones
```

| Opción | Qué hace | Por defecto |
|---|---|---|
| `--log` | `System`, `Application`, `Security` (uno o varios) | los tres |
| `--nivel` | `error`, `advertencia`, `info`, `auditoria_exito`, `auditoria_fallo` (solo para `eventos`) | `error` |
| `--dias` | Revisar los últimos N días (`0` = sin límite) | `7` (`salud`, `seguridad` y `reporte`: `30`) |
| `--max` | Máximo de eventos a leer por log | `5000` (`salud`, `seguridad` y `reporte`: `20000`) |
| `--id` | Solo estos Event IDs | todos |
| `--mostrar` | Cuántos eventos mostrar en pantalla por log | `10` |
| `--exportar` | Guardar en `salidas/` como `csv` o `json` | — |
| `--sin-anonimizar` | Exportar o generar el reporte sin ocultar datos (solo uso local) | — |
| `--servidor` | Equipo remoto (nombre o IP) | este equipo |
| `--desde-archivo` | Analizar un JSON (ejemplo o exportación) en vez del Visor de eventos | — |
| `--salida` | Ruta del reporte HTML (solo `reporte`) | `salidas/reporte_FECHA.html` |
| `--abrir` | Abrir el reporte en el navegador (solo `reporte`) | — |

### Salud del sistema

```powershell
python main.py salud                  # últimos 30 días
python main.py salud --dias 90
python main.py salud --exportar csv   # guarda los eventos de los hallazgos, anonimizados
```

```
WELA · Salud del sistema — últimos 30 días
Eventos revisados: System 984, Application 1372

[MEDIA] Servicio detenido inesperadamente — 1 vez
        El 2026-12-03 15:31
        NVIDIA Telemetry Container (1)
        Un servicio de Windows o de un programa se cerró por error.
        Qué hacer: Si es siempre el mismo, actualiza o reinstala el programa al que pertenece.

[BAJA ] Servicio que no pudo iniciar — 8 veces
        Del 2026-11-08 al 2026-12-03 13:32
        Google Update Servicio (gupdate) (8)
        ...
```

Los eventos repetidos se agrupan en un solo hallazgo con contador, y cuando se puede se indica **qué**
falló (la aplicación, el servicio o el disco). Los hallazgos salen ordenados por gravedad:

| Gravedad | Qué detecta | Event IDs |
|---|---|---|
| Alta | Pantallazo azul (BSOD) | 1001 BugCheck |
| Alta | Apagado inesperado | 41 Kernel-Power |
| Alta | Error de hardware (WHEA) | 17, 18, 19, 47 |
| Alta | Sector dañado / error del controlador de disco | 7, 11 Disk |
| Alta | Sistema de archivos dañado | 55 NTFS |
| Media | El apagado anterior fue inesperado | 6008 EventLog |
| Media | Errores y reintentos de disco | 51, 153 Disk |
| Media | El driver de video se reinició | 4101 Display, nvlddmkm, amdkmdag |
| Media | Servicio detenido inesperadamente | 7031, 7034 |
| Media | Aplicación cerrada por error | 1000 Application Error |
| Baja | Servicio que no pudo iniciar | 7000, 7009 |
| Baja | Aplicación que dejó de responder | 1002 Application Hang |

Cada regla compara Event ID **y** fuente (los IDs se repiten entre programas) e ignora el nivel, porque
Windows registra algunos eventos graves, como Kernel-Power 41, con nivel "información".

### Seguridad

```powershell
python main.py seguridad              # últimos 30 días (abre la terminal como administrador)
python main.py seguridad --dias 7
python main.py seguridad --exportar json
```

```
WELA · Seguridad — últimos 30 días
Eventos revisados: Security 8421, System 989

[ALTA ] Inicios de sesión fallidos — 8 veces
        Del 2026-12-03 al 2026-12-03 14:05
        pepe (7), admin desde 198.51.100.9 (1)
        ¡Atención! 1 ráfaga(s) de 5 o más en 10 minutos:
          2026-12-03 14:00 a 14:05 — 6 intentos
        ...
```

| Gravedad | Qué detecta | Event IDs |
|---|---|---|
| Alta | Se borró el log de seguridad o del sistema | 1102, 104 |
| Alta | Usuario agregado al grupo Administradores | 4732 (solo ese grupo) |
| Alta | Se creó una cuenta de usuario | 4720 |
| Alta | **Posible fuerza bruta:** 5 o más inicios fallidos en 10 minutos | 4625 |
| Media | Cuenta bloqueada | 4740 |
| Media | Inicio de sesión por Escritorio remoto | 4624 tipo 10 |
| Media | Se instaló un servicio nuevo | 7045, 4697 |
| Baja | Inicios de sesión fallidos sueltos (sin ráfagas) | 4625 |

Las cuentas, IPs y grupos se leen de los campos internos del evento, que no cambian con el idioma de
Windows. Sin permisos de administrador, la herramienta lo avisa y revisa solo el log System.

> **Uso responsable:** revisa solo tus propios equipos o los que administres con permiso.

### Reporte HTML y resumen ejecutivo (PDF)

```powershell
python main.py reporte --abrir        # últimos 30 días, se abre en el navegador
python main.py reporte --dias 90
python main.py reporte --desde-archivo datos/eventos_ejemplo.json --abrir   # demo, sin Windows
```

Un solo archivo `.html` en `salidas/`, sin instalar nada más:

- **Semáforo** general: verde (todo en orden), ámbar (hay detalles que revisar) o rojo (requiere atención).
- **Indicadores:** eventos revisados, errores, problemas de salud y alertas de seguridad.
- **Resumen ejecutivo:** las acciones más importantes primero, con qué hacer en cada una.
- **Gráficas** (Chart.js): problemas por día, hallazgos más frecuentes y un mapa de calor por día y hora.
- **Detalle** de cada hallazgo de salud y seguridad, incluidas las ráfagas de fuerza bruta.
- **PDF:** el botón *Guardar PDF* usa la impresión del navegador; los estilos de impresión dejan un
  resumen ejecutivo limpio en A4.
- Modo oscuro automático, diseño adaptable al celular y anonimizado por defecto.

Está hecho con HTML5, CSS y JavaScript sin frameworks: Python arma la página con su librería estándar
(`winlogs/reporte/`). Las gráficas cargan Chart.js desde CDN; sin internet el resto del reporte se ve igual.

### Ejecución diaria

```powershell
.\scripts\Programar-Tarea.ps1                   # reporte diario a las 09:00
.\scripts\Programar-Tarea.ps1 -Hora 20:30 -ConAdmin   # incluye Security (PowerShell como administrador)
.\scripts\Programar-Tarea.ps1 -Quitar
```

### Log Security

Windows solo deja leer el log **Security** con permisos de administrador. Abre la terminal con
*Ejecutar como administrador*; si no, la herramienta avisa y sigue con los demás logs.

### Equipos remotos

`--servidor` lee los logs de otro equipo de la red. Requiere una cuenta con permisos en ese equipo y que el
firewall permita la administración remota del registro de eventos. Úsalo solo en equipos que administres.

## Privacidad

Los eventos pueden contener nombres de usuario, nombre del equipo, IPs y rutas personales.

- Las exportaciones se **anonimizan por defecto**: el mismo usuario siempre se vuelve `USUARIO_1`, el mismo
  equipo `EQUIPO_1`, la misma IP `IP_1`; también se ocultan correos, SIDs de usuario y rutas
  `C:\Users\<nombre>`.
- `salidas/` y los archivos `.csv`/`.json` están en `.gitignore`: **las exportaciones nunca se suben** a GitHub.
- Los reportes HTML también se anonimizan por defecto y se guardan en `salidas/`.
- La demo publicada usa **solo eventos sintéticos** (`datos/eventos_ejemplo.json`): tus logs reales nunca
  salen de tu computadora.
- Todo texto que viene de los eventos se escapa en el reporte, para que un nombre de cuenta malicioso
  no pueda inyectar código.
- La anonimización es una protección razonable, no perfecta: revisa un archivo antes de compartirlo.

## Estructura

```
├── main.py                 # Punto de entrada y opciones de línea de comandos
├── winlogs/
│   ├── lector.py           # Lee eventos con pywin32 y los convierte en diccionarios
│   ├── filtros.py          # Filtros por nivel, Event ID y fecha
│   ├── anonimizar.py       # Oculta usuarios, equipos, IPs, correos y SIDs
│   ├── exportar.py         # CSV (compatible con Excel) y JSON
│   ├── archivo.py          # Leer eventos desde JSON (demo, tests, otros sistemas)
│   ├── reglas/
│   │   ├── __init__.py     # Motor de reglas: agrupa eventos en hallazgos
│   │   ├── salud.py        # Reglas de salud del sistema
│   │   └── seguridad.py    # Reglas de seguridad (inicios de sesión, cuentas, servicios)
│   └── reporte/            # Reporte HTML: plantilla, estilos y gráficas
├── datos/
│   ├── eventos_ejemplo.json   # Eventos SINTÉTICOS para la demo y los tests
│   └── generar_ejemplo.py     # Cómo se generan (semilla fija)
├── tests/                  # pytest: corren en cualquier sistema, sin pywin32
├── scripts/
│   ├── Install.ps1         # Instalador
│   └── Programar-Tarea.ps1 # Reporte diario con el Programador de tareas
├── .github/workflows/ci.yml   # Tests en Linux y Windows + publicación de la demo
├── salidas/                # Exportaciones locales (no se suben)
├── requirements.txt        # Para usarlo: pywin32
├── requirements-dev.txt    # Para desarrollar: pytest
└── PLAN_DE_MEJORA.md       # Hoja de ruta de la suite
```

## Hoja de ruta

- [x] **Fase 1 — Base sólida:** lectura completa, manejo de errores, opciones, anonimización y exportación
- [x] **Fase 2 — Salud del sistema (WELA 2.0):** apagados inesperados, pantallazos azules, errores de disco, aplicaciones que fallan
- [x] **Fase 3 — Seguridad (WELA 3.0):** inicios de sesión fallidos, usuarios nuevos, cambios de privilegios, logs borrados
- [x] **Fase 4 — Reporte y automatización (AWELA):** reporte HTML con PDF, datos de ejemplo, tests, CI y ejecución programada
- [x] **4.0 LTS:** versión de soporte a largo plazo. Solo recibe correcciones de errores y de
  seguridad (`4.0.x`); las funciones nuevas van en [PADRINO](#versión-pro-padrino).
  - **4.0.1:** el reporte anonimizado ocultaba la IP de los hallazgos pero no la cuenta ("ana desde
    IP_1", "soporte2"). Ahora la cuenta también sale como `USUARIO_n`, con el mismo marcador que en los
    mensajes; las cuentas del sistema (`SISTEMA`) se siguen viendo.

## Desarrollo

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest                    # 53 tests, sin pywin32
python datos/generar_ejemplo.py     # regenerar los eventos de ejemplo
```

La integración continua corre los tests en Linux (Python 3.10 y 3.14) y en Windows, y publica el
reporte de demo en GitHub Pages.

## Versión Pro: PADRINO

**PADRINO** — *Platform Audit, Detection & Response for Infrastructure, Nodes & Operations* — es la
edición profesional de la familia, en desarrollo. Junta AWELA y AWELO para **infraestructura híbrida**:

- Equipos **Windows y Linux en un solo reporte**, con los mismos hallazgos y la misma escala de gravedad.
- **Varios equipos a la vez**: servidores, estaciones de trabajo y máquinas virtuales.
- **Correlación entre equipos**: por ejemplo, la misma IP intentando entrar por RDP en Windows y por SSH en Linux.
- **Historial y tendencias** para ver si un problema empeora con el tiempo.
- **Alertas y reportes programados** para el equipo de TI o la dirección.
- **Teléfonos de la empresa**: estado de seguridad (parches, cifrado, root, apps fuera de la tienda)
  a través del MDM que ya uses, sin leer ubicación ni contenido personal.

¿Te interesa PADRINO para tu empresa, o quieres soporte o una versión a la medida? Escríbeme a
**[professional.sarmientojose96@gmail.com](mailto:professional.sarmientojose96@gmail.com)**.

## Licencia

[MIT](LICENSE)
