from conftest import EJEMPLO, evento
from winlogs.reglas import evaluar
from winlogs.reglas.salud import REGLAS_SALUD
from winlogs.reglas.seguridad import REGLAS_SEGURIDAD
from winlogs.reporte import generar_html

import main

AUDITORIA = "Microsoft-Windows-Security-Auditing"


def reporte(eventos, **kw):
    return generar_html(eventos, evaluar(eventos, REGLAS_SALUD),
                        evaluar(eventos, REGLAS_SEGURIDAD), **kw)


def test_reporte_de_ejemplo_completo(eventos_ejemplo):
    pagina = reporte(eventos_ejemplo, logs_revisados=["System", "Application", "Security"],
                     anonimizar=False)
    assert pagina.startswith("<!DOCTYPE html>")
    assert "{{" not in pagina                       # no quedó ningún hueco de la plantilla
    assert 'class="semaforo rojo"' in pagina
    assert "Resumen ejecutivo" in pagina and "Posible ataque de fuerza bruta" in pagina
    assert "chart.js" in pagina and 'id="datos-reporte"' in pagina


def test_semaforo_verde_sin_hallazgos():
    pagina = reporte([evento(7036, "Service Control Manager")])
    assert 'class="semaforo verde"' in pagina and "La wela está tranquila" in pagina


def test_texto_de_eventos_se_escapa():
    # Un atacante controla el nombre de cuenta de un inicio fallido remoto
    d = ["-"] * 21
    d[5], d[19] = "<script>alert(1)</script>", "203.0.113.9"
    pagina = reporte([evento(4625, AUDITORIA, log="Security", datos=d)], anonimizar=False)
    assert "<script>alert(1)</script>" not in pagina
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in pagina


def test_reporte_anonimizado_oculta_equipo_e_ip():
    d = ["-"] * 21
    d[5], d[19] = "ana", "203.0.113.9"
    pagina = reporte([evento(4625, AUDITORIA, log="Security", datos=d, equipo="PC-SECRETA")])
    assert "PC-SECRETA" not in pagina and "203.0.113.9" not in pagina
    assert "EQUIPO_1" in pagina


def test_aviso_cuando_no_se_reviso_security():
    pagina = reporte([evento(7036, "Service Control Manager")], seguridad_revisada=False)
    assert "No se pudo leer el log <strong>Security</strong>" in pagina


def test_main_reporte_desde_archivo(tmp_path):
    salida = tmp_path / "reporte.html"
    assert main.main(["reporte", "--desde-archivo", str(EJEMPLO), "--salida", str(salida)]) == 0
    assert salida.exists() and "AWELA" in salida.read_text(encoding="utf-8")


def test_main_salud_y_seguridad_desde_archivo(capsys):
    assert main.main(["salud", "--desde-archivo", str(EJEMPLO)]) == 0
    assert "Pantallazo azul" in capsys.readouterr().out
    assert main.main(["seguridad", "--desde-archivo", str(EJEMPLO)]) == 0
    assert "ráfaga" in capsys.readouterr().out


def test_main_archivo_inexistente(capsys):
    assert main.main(["salud", "--desde-archivo", "no_existe.json"]) == 1


def test_reporte_anonimizado_oculta_las_cuentas_de_los_hallazgos(eventos_ejemplo, monkeypatch):
    """Hasta 4.0.0 se ocultaba la IP de "ana desde 203.0.113.45" pero no "ana" (4.0.1)."""
    import re
    monkeypatch.setattr("getpass.getuser", lambda: "pepe")   # no depende de quién corre la prueba
    pagina = reporte(eventos_ejemplo)
    objetos = re.findall(r"<li>([^<]+)<b>", pagina)
    assert any(o.startswith("USUARIO_") and " desde IP_" in o for o in objetos)
    assert any(o.startswith("USUARIO_") and o.endswith(" (local)") for o in objetos)
    for cuenta in ("ana", "administrador", "admin", "soporte", "soporte2"):
        assert not [o for o in objetos if o == cuenta or o.startswith(cuenta + " ")], cuenta
    sin_anonimizar = re.findall(r"<li>([^<]+)<b>", reporte(eventos_ejemplo, anonimizar=False))
    assert "ana desde 203.0.113.45" in sin_anonimizar                 # sin anonimizar, tal cual
