from conftest import evento
from winlogs.anonimizar import Anonimizador, anonimizar_eventos


def anon():
    return Anonimizador(usuarios=["pepe"], equipos=["PC-PEPE"])


def test_marcadores_consistentes():
    a = anon()
    assert a.marcador("USUARIO", "pepe") == a.marcador("USUARIO", "pepe")
    assert a.marcador("IP", "10.0.0.5") != a.marcador("IP", "10.0.0.6")


def test_oculta_usuario_equipo_ruta_ip_correo_y_sid():
    texto = (r"pepe inició en PC-PEPE desde 10.1.2.3, archivo C:\Users\pepe\doc.txt, "
             "correo pepe@ejemplo.com, SID S-1-5-21-1111-2222-3333-1001")
    limpio = anon().texto(texto)
    for dato in ("pepe", "PC-PEPE", "10.1.2.3", "ejemplo.com", "S-1-5-21-1111"):
        assert dato not in limpio
    assert "USUARIO_" in limpio and "EQUIPO_" in limpio and "IP_" in limpio


def test_respeta_ips_genericas():
    assert "127.0.0.1" in anon().texto("conexión local 127.0.0.1")


def test_oculta_campos_de_cuenta_en_mensajes_de_seguridad():
    limpio = anon().texto("Nombre de cuenta:\tmaria\nAccount Name: juan")
    assert "maria" not in limpio and "juan" not in limpio


def test_anonimizar_eventos_no_modifica_el_original():
    original = evento(41, "x", mensaje="hola pepe", equipo="PC-PEPE")
    [copia] = anonimizar_eventos([original], anon())
    assert original["mensaje"] == "hola pepe" and original["equipo"] == "PC-PEPE"
    assert "pepe" not in copia["mensaje"] and copia["equipo"].startswith("EQUIPO_")


# --- Objetos de los hallazgos (4.0.1) -----------------------------------------

import pytest  # noqa: E402


@pytest.mark.parametrize("clave, objeto, esperado", [
    ("inicio_fallido", "ana desde 203.0.113.5", "USUARIO_1 desde IP_1"),
    ("inicio_fallido", "ana (local)", "USUARIO_1 (local)"),
    ("inicio_remoto", "soporte desde 198.51.100.23", "USUARIO_1 desde IP_1"),
    ("usuario_creado", "soporte2", "USUARIO_1"),
    ("cuenta_bloqueada", "Administrador", "USUARIO_1"),
    ("admin_agregado", "S-1-5-21-1000-2000-3000-1005", "SID_1"),
    ("inicio_fallido", "SISTEMA (local)", "SISTEMA (local)"),       # cuenta del sistema: visible
    # Reglas cuyo objeto no es una cuenta: solo los patrones de siempre
    ("servicio_instalado", "WinSvcHelper", "WinSvcHelper"),
    ("disco_sector", r"\Device\Harddisk1\DR1", r"\Device\Harddisk1\DR1"),
    ("app_error", r"C:\Users\ana\app.exe", r"C:\Users\USUARIO_1\app.exe"),
])
def test_objeto(clave, objeto, esperado):
    assert anon().objeto(clave, objeto) == esperado


def test_objeto_y_mensaje_comparten_marcadores():
    """La misma cuenta es el mismo USUARIO_n en el objeto y en el mensaje del evento."""
    a = anon()
    assert a.objeto("inicio_fallido", "luis desde 203.0.113.5") == "USUARIO_1 desde IP_1"
    assert a.texto("Nombre de cuenta: luis\nDirección de red de origen: 203.0.113.5") == \
        "Nombre de cuenta: USUARIO_1\nDirección de red de origen: IP_1"


def test_las_claves_con_cuenta_existen():
    from winlogs.anonimizar import CLAVES_CON_CUENTA
    from winlogs.reglas.salud import REGLAS_SALUD
    from winlogs.reglas.seguridad import REGLAS_SEGURIDAD
    assert CLAVES_CON_CUENTA <= {r.clave for r in REGLAS_SALUD + REGLAS_SEGURIDAD}
