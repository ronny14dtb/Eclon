from dataclasses import dataclass
from enum import Enum


class TipoPlan(Enum):
    GRATIS = "gratis"
    BASICO = "basico"
    PRO = "pro"
    ILIMITADO = "ilimitado"


@dataclass(frozen=True)
class PlanSuscripcion:
    tipo: TipoPlan
    max_eclones: int
    max_mensajes_mes: int
    max_turnos_indexados: int

    @staticmethod
    def desde_tipo(tipo: TipoPlan) -> "PlanSuscripcion":
        reglas = {
            TipoPlan.GRATIS: PlanSuscripcion(
                tipo=TipoPlan.GRATIS,
                max_eclones=1,
                max_mensajes_mes=20,
                max_turnos_indexados=500,
            ),
            TipoPlan.BASICO: PlanSuscripcion(
                tipo=TipoPlan.BASICO,
                max_eclones=3,
                max_mensajes_mes=1500,
                max_turnos_indexados=10000,
            ),
            TipoPlan.PRO: PlanSuscripcion(
                tipo=TipoPlan.PRO,
                max_eclones=10,
                max_mensajes_mes=5000,
                max_turnos_indexados=100000,
            ),
            TipoPlan.ILIMITADO: PlanSuscripcion(
                tipo=TipoPlan.ILIMITADO,
                max_eclones=9999,
                max_mensajes_mes=15000,
                max_turnos_indexados=500000,
            ),
        }
        return reglas[tipo]


@dataclass(frozen=True)
class NombrePersona:
    valor: str

    def __post_init__(self):
        limpio = self.valor.strip()
        if not limpio:
            raise ValueError("El nombre de la persona no puede estar vacío.")
        object.__setattr__(self, "valor", limpio)