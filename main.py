"""Revisa eventos del Visor de eventos de Windows.

Ejemplos:
    python main.py                                   # errores de los últimos 7 días
    python main.py --log System --nivel error advertencia --dias 3
    python main.py --id 41 6008 --dias 30            # apagados inesperados
    python main.py --exportar csv                    # guarda en salidas/ (anonimizado)

Para leer el log Security hay que abrir la terminal como administrador.
"""

import argparse
import sys
import textwrap

LARGO_MENSAJE = 400  # caracteres que se muestran de cada mensaje en pantalla


def crear_parser():
    from winlogs.exportar import FORMATOS
    from winlogs.filtros import NIVELES_VALIDOS

    parser = argparse.ArgumentParser(
        description="Revisa eventos del Visor de eventos de Windows.",
        epilog="Para leer Security, ejecuta la terminal como administrador.",
    )
    parser.add_argument("--log", nargs="+", default=["System", "Application", "Security"],
                        choices=["System", "Application", "Security"], metavar="LOG",
                        help="Logs a revisar: System, Application, Security (por defecto los tres).")
    parser.add_argument("--nivel", nargs="+", default=["error"], choices=NIVELES_VALIDOS,
                        metavar="NIVEL",
                        help=f"Niveles a mostrar: {', '.join(NIVELES_VALIDOS)} (por defecto: error).")
    parser.add_argument("--dias", type=int, default=7,
                        help="Revisar los últimos N días; 0 = sin límite (por defecto: 7).")
    parser.add_argument("--max", type=int, default=5000, dest="maximo",
                        help="Máximo de eventos a leer por log (por defecto: 5000).")
    parser.add_argument("--id", nargs="+", type=int, dest="ids", metavar="ID",
                        help="Solo estos Event IDs (por ejemplo: --id 41 6008).")
    parser.add_argument("--mostrar", type=int, default=10,
                        help="Cuántos eventos mostrar en pantalla por log (por defecto: 10).")
    parser.add_argument("--exportar", choices=FORMATOS,
                        help="Guardar los eventos filtrados en salidas/ como csv o json.")
    parser.add_argument("--sin-anonimizar", action="store_true",
                        help="Exportar sin ocultar usuarios, equipos e IPs (solo para uso local).")
    parser.add_argument("--servidor",
                        help="Equipo remoto (nombre o IP). Requiere permisos y reglas de firewall.")
    return parser


def mostrar_evento(e):
    print(f"  [{e['fecha']:%Y-%m-%d %H:%M:%S}] {e['nivel'].upper():<11} "
          f"ID {e['event_id']:<5} {e['fuente']}")
    mensaje = " ".join(e["mensaje"].split())  # una sola línea
    if len(mensaje) > LARGO_MENSAJE:
        mensaje = mensaje[:LARGO_MENSAJE] + "…"
    if mensaje:
        print(textwrap.indent(textwrap.fill(mensaje, width=100), "      "))


def main(argv=None):
    # Algunos mensajes traen caracteres que la consola no puede mostrar
    sys.stdout.reconfigure(errors="replace")

    try:
        from winlogs import lector
        from winlogs.anonimizar import anonimizar_eventos
        from winlogs.exportar import exportar
        from winlogs.filtros import fecha_desde_dias, filtrar
    except ImportError as e:
        print(f"Falta una dependencia ({e.name}). Instálala con:\n"
              "    py -m pip install -r requirements.txt\n"
              "Esta herramienta solo funciona en Windows.")
        return 1

    args = crear_parser().parse_args(argv)
    desde = fecha_desde_dias(args.dias)
    periodo = f"últimos {args.dias} días" if desde else "todo el historial disponible"
    print(f"Revisando {', '.join(args.log)} — niveles: {', '.join(args.nivel)} — {periodo}")

    todos, resumen = [], []
    for log in args.log:
        print(f"\n=== {log} ===")
        try:
            leidos = lector.leer_eventos(log, maximo=args.maximo, desde=desde,
                                         servidor=args.servidor)
        except lector.LogSinPermiso:
            print("  Sin permiso para leer este log. Abre la terminal como administrador.")
            resumen.append((log, None, None))
            continue
        except Exception as e:  # noqa: BLE001 — p. ej. servidor remoto inaccesible
            print(f"  No se pudo leer: {e}")
            resumen.append((log, None, None))
            continue

        encontrados = filtrar(leidos, niveles=args.nivel, ids=args.ids)
        resumen.append((log, len(leidos), len(encontrados)))
        todos.extend(encontrados)

        if not encontrados:
            print("  Sin eventos que cumplan los filtros.")
        for e in encontrados[:args.mostrar]:
            mostrar_evento(e)
        if len(encontrados) > args.mostrar:
            print(f"  … y {len(encontrados) - args.mostrar} más "
                  f"(usa --mostrar o --exportar para verlos todos)")

    print("\n=== Resumen ===")
    for log, leidos, encontrados in resumen:
        if leidos is None:
            print(f"  {log:<12} no disponible")
        else:
            print(f"  {log:<12} {encontrados:>5} encontrados de {leidos} revisados")

    if args.exportar:
        datos = todos if args.sin_anonimizar else anonimizar_eventos(todos)
        ruta = exportar(datos, args.exportar)
        nota = "SIN anonimizar: no lo compartas" if args.sin_anonimizar else "anonimizado"
        print(f"\nExportado ({nota}): {ruta}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
