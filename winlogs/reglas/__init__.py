"""Motor de reglas: convierte eventos sueltos en hallazgos agrupados.

Una *regla* describe un problema conocido (qué Event IDs y fuentes lo
indican, qué tan grave es y qué hacer). Al evaluar las reglas sobre una lista
de eventos se obtienen *hallazgos*: un hallazgo junta todos los eventos de una
misma regla, cuenta cuántas veces pasó y, si la regla sabe extraer un
"objeto" (la aplicación que falló, el servicio que se cayó...), cuenta
también cuántas veces fue cada uno.

Importante: los Event IDs se repiten entre fuentes (el 1001 es un pantallazo
azul si viene de BugCheck, pero un log cualquiera si viene de otra app), por
eso cada regla compara ID **y** fuente. El nivel se ignora: Windows marca
algunos eventos críticos (como Kernel-Power 41) con nivel "info".
"""

import re
from collections import Counter
from dataclasses import dataclass, field

GRAVEDADES = ("alta", "media", "baja")


@dataclass(frozen=True)
class Regla:
    clave: str                 # identificador corto, p. ej. "apagado_inesperado"
    titulo: str                # texto que ve la persona
    ids: frozenset             # Event IDs que activan la regla
    fuentes: frozenset         # fuentes válidas, en minúsculas
    gravedad: str              # "alta", "media" o "baja"
    explicacion: str           # qué significa, en lenguaje sencillo
    recomendacion: str         # qué hacer
    logs: frozenset = frozenset({"System", "Application"})
    extraer: tuple = ()        # regex con un grupo: el "objeto" (app, servicio, disco...)

    def coincide(self, evento):
        return (evento["event_id"] in self.ids
                and evento["fuente"].lower() in self.fuentes
                and evento["log"] in self.logs)

    def objeto(self, evento):
        """Qué aplicación/servicio/dispositivo causó el evento, si se puede saber."""
        for patron in self.extraer:
            m = re.search(patron, evento["mensaje"], flags=re.IGNORECASE)
            if m:
                return m.group(1).strip().rstrip(".,")
        return None


@dataclass
class Hallazgo:
    regla: Regla
    eventos: list = field(default_factory=list)

    @property
    def cantidad(self):
        return len(self.eventos)

    @property
    def ultimo(self):
        return max(e["fecha"] for e in self.eventos)

    @property
    def primero(self):
        return min(e["fecha"] for e in self.eventos)

    @property
    def por_objeto(self):
        """Counter {objeto: veces}. Agrupa sin distinguir mayúsculas."""
        nombres, conteo = {}, Counter()
        for e in self.eventos:
            obj = self.regla.objeto(e)
            if obj:
                clave = obj.lower()
                nombres.setdefault(clave, obj)
                conteo[nombres[clave]] += 1
        return conteo


def evaluar(eventos, reglas):
    """Aplica las reglas y regresa los hallazgos, del más grave al menos grave.

    Dentro de la misma gravedad, primero los que pasaron más veces.
    """
    hallazgos = {}
    for evento in eventos:
        for regla in reglas:
            if regla.coincide(evento):
                hallazgos.setdefault(regla.clave, Hallazgo(regla)).eventos.append(evento)
                break  # un evento cuenta para una sola regla
    return sorted(
        hallazgos.values(),
        key=lambda h: (GRAVEDADES.index(h.regla.gravedad), -h.cantidad),
    )
