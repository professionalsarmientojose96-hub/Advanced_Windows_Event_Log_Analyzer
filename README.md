# WELA — Windows Event Log Analyzer

*La wela que todo lo ve: lee el Visor de eventos para que tú no tengas que hacerlo.*

Herramienta en **Python** para revisar el **Visor de eventos de Windows** desde la terminal: lee los logs
System, Application y Security, filtra por nivel, fecha y Event ID, y exporta los resultados a CSV o JSON
**anonimizados** para analizarlos o compartirlos sin exponer datos del equipo.

Con `python main.py salud` además **diagnostica** el equipo: detecta pantallazos azules, apagados
inesperados, fallas de disco, del driver de video, de servicios y de aplicaciones, y explica en español
qué significa cada problema y qué hacer.

Versión actual: **WELA 2.0** (salud del sistema). La versión final será **AWELA** (*Advanced* WELA); ver [PLAN_DE_MEJORA.md](PLAN_DE_MEJORA.md).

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
- Python 3.9 o superior
- [pywin32](https://pypi.org/project/pywin32/) (se instala con el script)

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
| `--nivel` | `error`, `advertencia`, `info`, `auditoria_exito`, `auditoria_fallo` (no aplica a `salud`) | `error` |
| `--dias` | Revisar los últimos N días (`0` = sin límite) | `7` (`salud`: `30`) |
| `--max` | Máximo de eventos a leer por log | `5000` (`salud`: `20000`) |
| `--id` | Solo estos Event IDs | todos |
| `--mostrar` | Cuántos eventos mostrar en pantalla por log | `10` |
| `--exportar` | Guardar en `salidas/` como `csv` o `json` | — |
| `--sin-anonimizar` | Exportar sin ocultar datos (solo uso local) | — |
| `--servidor` | Equipo remoto (nombre o IP) | este equipo |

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
- La anonimización es una protección razonable, no perfecta: revisa un archivo antes de compartirlo.

## Estructura

```
├── main.py                 # Punto de entrada y opciones de línea de comandos
├── winlogs/
│   ├── lector.py           # Lee eventos con pywin32 y los convierte en diccionarios
│   ├── filtros.py          # Filtros por nivel, Event ID y fecha
│   ├── anonimizar.py       # Oculta usuarios, equipos, IPs, correos y SIDs
│   ├── exportar.py         # CSV (compatible con Excel) y JSON
│   └── reglas/
│       ├── __init__.py     # Motor de reglas: agrupa eventos en hallazgos
│       └── salud.py        # Reglas de salud del sistema
├── scripts/Install.ps1     # Instalador
├── salidas/                # Exportaciones locales (no se suben)
├── requirements.txt
└── PLAN_DE_MEJORA.md       # Hoja de ruta de la suite
```

## Hoja de ruta

- [x] **Fase 1 — Base sólida:** lectura completa, manejo de errores, opciones, anonimización y exportación
- [x] **Fase 2 — Salud del sistema (WELA 2.0):** apagados inesperados, pantallazos azules, errores de disco, aplicaciones que fallan
- [ ] **Fase 3 — Seguridad (WELA 3.0):** inicios de sesión fallidos, usuarios nuevos, cambios de privilegios, logs borrados
- [ ] **Fase 4 — Reporte y automatización (AWELA):** reporte en Quarto, datos de ejemplo, tests, CI y ejecución programada

## Licencia

[MIT](LICENSE)
