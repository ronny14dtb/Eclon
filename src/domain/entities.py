from dataclasses import dataclass, field
from typing import Literal


RolMensaje = Literal["usuario", "eclon"]


@dataclass
class Turno:
    autor: str
    texto: str


@dataclass
class BloqueMemoria:
    id_bloque: str
    contenido: str


@dataclass
class Mensaje:
    rol: RolMensaje
    texto: str


@dataclass
class Eclon:
    id_eclon: str
    nombre_objetivo: str
    descripcion_estilo: str = ""
    historial_corto: list[Mensaje] = field(default_factory=list)

    def agregar_mensaje(self, rol: RolMensaje, texto: str, limite_corto: int = 8) -> None:
        self.historial_corto.append(Mensaje(rol=rol, texto=texto))
        if len(self.historial_corto) > limite_corto:
            self.historial_corto = self.historial_corto[-limite_corto:]