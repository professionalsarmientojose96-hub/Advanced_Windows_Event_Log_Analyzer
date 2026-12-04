# Windows_Event_Logs_PY

Herramienta en **Python** para revisar el **Visor de eventos de Windows** desde la terminal: lee los logs
System, Application y Security, filtra por nivel, fecha y Event ID, y exporta los resultados a CSV o JSON
**anonimizados** para analizarlos o compartirlos sin exponer datos del equipo.

Es la base de una suite de análisis de salud del sistema y seguridad; ver [PLAN_DE_MEJORA.md](PLAN_DE_MEJORA.md).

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
| `--nivel` | `error`, `advertencia`, `info`, `auditoria_exito`, `auditoria_fallo` | `error` |
| `--dias` | Revisar los últimos N días (`0` = sin límite) | `7` |
| `--max` | Máximo de eventos a leer por log | `5000` |
| `--id` | Solo estos Event IDs | todos |
| `--mostrar` | Cuántos eventos mostrar en pantalla por log | `10` |
| `--exportar` | Guardar en `salidas/` como `csv` o `json` | — |
| `--sin-anonimizar` | Exportar sin ocultar datos (solo uso local) | — |
| `--servidor` | Equipo remoto (nombre o IP) | este equipo |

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
│   └── exportar.py         # CSV (compatible con Excel) y JSON
├── scripts/Install.ps1     # Instalador
├── salidas/                # Exportaciones locales (no se suben)
├── requirements.txt
└── PLAN_DE_MEJORA.md       # Hoja de ruta de la suite
```

## Hoja de ruta

- [x] **Fase 1 — Base sólida:** lectura completa, manejo de errores, opciones, anonimización y exportación
- [ ] **Fase 2 — Salud del sistema:** apagados inesperados, pantallazos azules, errores de disco, aplicaciones que fallan
- [ ] **Fase 3 — Seguridad:** inicios de sesión fallidos, usuarios nuevos, cambios de privilegios, logs borrados
- [ ] **Fase 4 — Reporte y automatización:** reporte en Quarto, datos de ejemplo, tests, CI y ejecución programada

## Licencia

[MIT](LICENSE)
