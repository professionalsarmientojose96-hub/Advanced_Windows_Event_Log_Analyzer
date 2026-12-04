# Plan de mejora — WELA (Windows Event Log Analyzer)

Nombres por versión: **WELA 2.0** = fase 2 (salud), **WELA 3.0** = fase 3 (seguridad),
**AWELA** (*Advanced Windows Event Log Analyzer*) = fase 4, versión final. Ramas: `wela-2.0`, `wela-3.0`...

Objetivo: pasar de un script que imprime errores a una **suite de análisis de eventos de Windows**
(salud del sistema + seguridad + reporte), lista para portafolio.

Cada fase termina en algo que funciona y se puede subir por sí solo. Las tareas están pensadas como
**un commit cada una** (los mensajes son sugerencias).

---

## Diagnóstico del estado actual

| # | Problema | Archivo | Impacto |
|---|---|---|---|
| 1 | `ReadEventLog()` regresa un bloque de eventos por llamada, no 1000: se revisan muchos menos de los que dice | `WindowsEventLogHandle.py` | Resultados incompletos |
| 2 | `event.StringInserts` puede ser `None` y el `for` truena con `TypeError` | `WindowsEventLogHandle.py` | El script se cae |
| 3 | Leer `Security` sin permisos de administrador lanza error y detiene todo | `WindowsEventLogHandle.py` | El script se cae |
| 4 | Tras instalar Python con winget, la misma ventana no ve `python` → ciclo infinito de instalación | `Install.ps1` | Instalador se cuelga |
| 5 | Exporta **todo el software instalado** a `programas.csv` para buscar "python" | `Install.ps1` | Fuga de información si se sube |
| 6 | Solo muestra fragmentos (`StringInserts`), no el mensaje completo del evento | `WindowsEventLogHandle.py` | Mensajes difíciles de leer |
| 7 | El README menciona un "launcher" que no existe; no hay `requirements.txt`, `.gitignore` ni licencia | Raíz | Proyecto incompleto |

✅ No hay logs reales ni datos sensibles en el repositorio (solo una IP privada de ejemplo en un comentario).

---

## Estructura objetivo (al terminar la fase 4)

```
Advanced_Windows_Event_Log_Analyzer/
├── main.py                    # Punto de entrada: python main.py --log System --dias 7
├── winlogs/
│   ├── __init__.py
│   ├── lector.py              # Lee eventos (local o remoto) y los normaliza
│   ├── filtros.py             # Por log, nivel, fechas, Event ID
│   ├── anonimizar.py          # Oculta usuarios, equipos e IPs antes de exportar
│   ├── exportar.py            # CSV / JSON
│   └── reglas/
│       ├── salud.py           # Apagados, pantallazos azules, disco, crashes
│       └── seguridad.py       # Logins fallidos, usuarios nuevos, logs borrados...
├── reporte/
│   ├── plantilla.html         # Reporte HTML5 (en winlogs/reporte/; antes se planeó Quarto)
│   └── estilos.css
├── datos/
│   └── eventos_ejemplo.json   # Eventos SINTÉTICOS para demo y tests
├── tests/
│   └── test_*.py
├── scripts/
│   ├── Install.ps1            # Instalador corregido
│   └── Programar-Tarea.ps1    # Ejecución diaria con el Programador de tareas
├── salidas/                   # Exportaciones locales (ignoradas por Git)
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

---

## Fase 1 — Base sólida

**Meta:** el script no se cae, lee lo que dice que lee y exporta datos limpios.

| # | Tarea | Detalle | Commit sugerido |
|---|---|---|---|
| 1.1 | Archivos base del repo | `.gitignore` (`salidas/`, `*.csv`, `*.json` salvo `datos/eventos_ejemplo.json`, `.venv/`, `__pycache__/`, `programas.csv`), `requirements.txt` (`pywin32`), `LICENSE` (MIT) | `Agrega gitignore, requirements y licencia` |
| 1.2 | Leer N eventos de verdad | Ciclo de `ReadEventLog()` hasta juntar N eventos o llegar al final del log | `Corrige la lectura para revisar N eventos` |
| 1.3 | Eventos sin texto | Tratar `StringInserts = None` | `Evita error con eventos sin StringInserts` |
| 1.4 | Permisos | `try/except` por log: si `Security` pide admin, avisar y seguir con los demás | `Maneja logs sin permiso de lectura` |
| 1.5 | Mensaje completo | `win32evtlogutil.SafeFormatMessage()` para el texto real del evento | `Muestra el mensaje completo del evento` |
| 1.6 | Modelo de datos | Convertir cada evento en un `dict` (fecha, log, nivel, fuente, event_id, equipo, mensaje) | `Normaliza los eventos en diccionarios` |
| 1.7 | Reestructurar | Mover a `winlogs/lector.py` y crear `main.py` | `Separa el lector en un módulo` |
| 1.8 | Opciones de línea de comandos | `argparse`: `--log`, `--nivel` (error/advertencia/info), `--dias`, `--max`, `--id` | `Agrega opciones de línea de comandos` |
| 1.9 | Anonimizar | Reemplazar usuarios, nombre del equipo, IPs y rutas `C:\Users\...` por marcadores (`USUARIO_1`, `EQUIPO_1`, `IP_1`) | `Agrega anonimización de datos sensibles` |
| 1.10 | Exportar | `--exportar csv|json` hacia `salidas/`, anonimizado por defecto (`--sin-anonimizar` para uso local) | `Exporta eventos a CSV y JSON` |
| 1.11 | Instalador | Detectar Python con `Get-Command python`, refrescar PATH tras winget, sin ciclo infinito, sin `programas.csv`, usar `py -m pip install -r requirements.txt` | `Corrige el instalador` |
| 1.12 | README | Qué hace, requisitos, instalación, ejemplos de uso, captura de salida | `Reescribe el README` |

**Listo cuando:** `python main.py --dias 7 --exportar csv` corre sin admin, muestra errores de System y
Application, avisa que Security requiere admin y genera un CSV anonimizado.

---

## Fase 2 — Salud del sistema (WELA 2.0) ✅

**Meta:** detectar problemas conocidos de la computadora, no solo listar errores.

| Event ID | Log / Fuente | Qué significa |
|---|---|---|
| 41 | System / Kernel-Power | Apagado inesperado (corte de luz, cuelgue) |
| 6008 | System / EventLog | El apagado anterior fue inesperado |
| 1001 | System / BugCheck | Pantallazo azul (BSOD) |
| 7, 51, 153 | System / disco | Sectores dañados o errores de lectura del disco |
| 1000 | Application / Application Error | Una aplicación se cerró por error |
| 1002 | Application / Application Hang | Una aplicación dejó de responder |
| 7031, 7034 | System / Service Control Manager | Un servicio se detuvo inesperadamente |

| # | Tarea | Commit sugerido |
|---|---|---|
| 2.1 | Catálogo de reglas de salud en `reglas/salud.py` (id, fuente, gravedad, explicación en español) | `Agrega reglas de salud del sistema` |
| 2.2 | Comando `python main.py salud` con resumen: cuántos de cada tipo y el más reciente | `Agrega el resumen de salud` |
| 2.3 | Agrupar repetidos (misma app que truena 30 veces = 1 hallazgo con contador) | `Agrupa eventos repetidos` |

**Listo cuando:** el resumen dice, por ejemplo, *"3 apagados inesperados en 7 días; Chrome se cerró 5 veces"*.

**Hecho (rama `wela-2.0`):** motor de reglas en `winlogs/reglas/__init__.py` (incluye 2.3: agrupa por regla
y por objeto: app, servicio o disco), 14 reglas en `winlogs/reglas/salud.py` (se agregaron WHEA, NTFS 55,
controlador de disco y driver de video) y comando `python main.py salud`. Se descartó NTFS 98 porque aparece
en cada arranque con "volumen sano".

---

## Fase 3 — Seguridad (WELA 3.0) ✅

**Meta:** detectar actividad sospechosa. Requiere ejecutar como administrador (log Security).

| Event ID | Qué detecta | Por qué importa |
|---|---|---|
| 4625 | Inicio de sesión fallido | Muchos seguidos = posible fuerza bruta |
| 4624 (tipo 10) | Inicio de sesión remoto (RDP) | Accesos remotos inesperados |
| 4720 | Se creó un usuario | Cuentas que nadie autorizó |
| 4732 | Usuario agregado a un grupo (Administradores) | Escalamiento de privilegios |
| 4740 | Cuenta bloqueada | Consecuencia de intentos fallidos |
| 1102 | Se borró el log de seguridad | Alguien intentando ocultar actividad |
| 7045 | Se instaló un servicio nuevo | Técnica común de persistencia de malware |

| # | Tarea | Commit sugerido |
|---|---|---|
| 3.1 | Catálogo de reglas en `reglas/seguridad.py` | `Agrega reglas de seguridad` |
| 3.2 | Regla de umbral: N inicios fallidos en X minutos → alerta | `Detecta intentos repetidos de inicio de sesión` |
| 3.3 | Comando `python main.py seguridad` con alertas ordenadas por gravedad | `Agrega el resumen de seguridad` |
| 3.4 | Aviso claro cuando no se ejecuta como admin | `Avisa cuando faltan permisos de administrador` |

**Listo cuando:** generando 5 contraseñas incorrectas a propósito en tu equipo, la herramienta las reporta como alerta.

**Hecho (rama `wela-3.0`):** 7 reglas en `winlogs/reglas/seguridad.py` (se agregaron 104 y 4697). El motor
ganó `condicion` (4624 solo tipo 10, 4732 solo Administradores), `obtener_objeto` desde los campos crudos del
evento (independientes del idioma) y `umbral`: 5 fallos en 10 minutos suben el hallazgo a gravedad alta y se
listan las ráfagas. `python main.py seguridad` avisa en un recuadro si falta admin y sigue con System. Los
campos crudos nunca se exportan.

> Uso responsable: la herramienta es para revisar **tus propios equipos** o los que administres con permiso.

---

## Fase 4 — Reporte, demo y automatización (AWELA) ✅

**Meta:** que se vea y funcione como los otros dos proyectos del portafolio.

| # | Tarea | Commit sugerido |
|---|---|---|
| 4.1 | `datos/eventos_ejemplo.json`: eventos **sintéticos** (inventados) que cubran todas las reglas | `Agrega eventos de ejemplo sintéticos` |
| 4.2 | Opción `--desde-archivo` para analizar un JSON en lugar del log real (así corre en cualquier sistema) | `Permite analizar eventos desde archivo` |
| 4.3 | Tests con `pytest`: lectura de JSON, filtros, anonimización y cada regla | `Agrega tests` |
| 4.4 | Reporte en Quarto: tarjetas (errores, alertas de seguridad, apagados), eventos por día, mapa de calor por hora, tabla de alertas | `Agrega reporte en Quarto` |
| 4.5 | GitHub Actions: tests en cada push + publicar el reporte de demo (datos sintéticos) en GitHub Pages | `Agrega CI y publicación del reporte de demo` |
| 4.6 | `scripts/Programar-Tarea.ps1`: ejecución diaria con el Programador de tareas, exportando a `salidas/` | `Agrega ejecución diaria programada` |
| 4.7 | README final: link al reporte, insignia de CI, capturas | `Actualiza el README con reporte y CI` |

**Listo cuando:** el repo tiene insignia verde, link a un reporte publicado con datos de ejemplo y tus
logs reales nunca salen de tu computadora.

**Hecho (rama `awela`):** se cambió Quarto por un reporte **HTML5 + CSS + Chart.js** generado con la
librería estándar de Python (`winlogs/reporte/`), para no instalar R ni Quarto. Incluye semáforo,
indicadores, resumen ejecutivo, gráficas, mapa de calor y un botón *Guardar PDF* con estilos de impresión.
Misma identidad visual que inflacion_personal, con acento verde azulado. 2 114 eventos sintéticos con
semilla fija, `--desde-archivo`, 53 tests, CI en Linux y Windows, demo en GitHub Pages y
`Programar-Tarea.ps1`.

---

## Después de la fase 4: AWELA 4.0 es LTS

**AWELA 4.0 es la versión LTS (soporte a largo plazo).** Ya no recibe funciones nuevas, solo
correcciones de errores y de seguridad (`4.0.x`). Lo mismo aplica a su hermana para Linux,
[AWELO](https://github.com/professionalsarmientojose96-hub/AWELO).

Todo lo nuevo se construye en **PADRINO** (*Platform Audit, Detection & Response for Infrastructure,
Nodes & Operations*), la versión Pro híbrida. PADRINO parte de una copia del código, así que AWELA no
se reorganiza para él. Incluye el núcleo común, el agente por equipo, el historial y el módulo de
móviles. El detalle está en la
[fase 5 del plan de AWELO](https://github.com/professionalsarmientojose96-hub/AWELO/blob/main/PLAN_DE_MEJORA.md#fase-5--puente-a-padrino-futuro-fuera-de-este-plan-awela-y-awelo-quedan-lts).

---

## Reglas de privacidad (todas las fases)

- Nunca subir logs reales: `salidas/` y exportaciones están en `.gitignore`.
- La exportación anonimiza por defecto.
- El reporte publicado y los tests usan solo `datos/eventos_ejemplo.json` (sintético).
- No subir `programas.csv` ni inventarios del equipo.
- Si en algún momento usas logs de una computadora del trabajo, no salen de esa computadora.

---

## Flujo de trabajo sugerido

1. Trabajar cada fase en una rama (`fase-1-base`, `fase-2-salud`, ...).
2. Un commit por tarea, con los mensajes sugeridos.
3. Probar antes de cada commit: `python main.py ...` y, desde la fase 4, `pytest`.
4. Al terminar la fase, unir la rama a `main` y subir.

## Orden y esfuerzo estimado

| Fase | Esfuerzo | Valor para el portafolio |
|---|---|---|
| 1. Base sólida | Medio | Indispensable: sin esto lo demás se cae |
| 2. Salud | Bajo | Medio |
| 3. Seguridad | Medio | **Alto** |
| 4. Reporte y automatización | Alto | **Alto**: une Python con lo que ya hiciste en R/Quarto |
