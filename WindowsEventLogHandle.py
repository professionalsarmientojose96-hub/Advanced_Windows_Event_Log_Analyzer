import win32evtlog

log_types = ['System', 'Application', 'Security']
server = None
flags = win32evtlog.EVENTLOG_BACKWARDS_READ | win32evtlog.EVENTLOG_SEQUENTIAL_READ
# La idea es encontrar errores recientes 
events_to_check = 1000  # Se revisaran los ultimos 1000 eventos

for log_type in log_types:
    print(f"\n=== Leyendo {log_type} ===")
    handle = win32evtlog.OpenEventLog(server, log_type)
    events = win32evtlog.ReadEventLog(handle, flags, 0, events_to_check)
    error_events = [event for event in events if event.EventType == 1]  # Filtrando los errores (1)

    # Se imprimiran los ultimos 10 errores con formato amigable.
    for event in error_events[:10]:
        print(f"Hora: {event.TimeGenerated.Format()}")
        print(f"Fuente: {event.SourceName}")
        print(f"Identificador del Evento: {event.EventID}")
        print("Mensaje de Error:")
        for msg in event.StringInserts:
            if msg:
                print(f"  {msg}")
        print()
    win32evtlog.CloseEventLog(handle) 

# Evita que el archivo donde estan los logs quede bloqueado por lectura que no se cerro

# server = '192.168.1.50'  Aqui va la direccion IP del servidor de logs remoto
# handle = win32evtlog.OpenEventLog(server, logtype)    Aqui se abre esa conexion.
# Sugerencia deben revisarse las reglas de firewall en caso de no lograr conectarse correctamente.