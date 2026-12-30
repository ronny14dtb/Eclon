from abc import ABC, abstractmethod
from .entities import Turno, BloqueMemoria, Mensaje


class ChatParserPort(ABC):
    @abstractmethod
    def parsear(self, ruta_archivo: str, nombre_objetivo: str) -> list[Turno]:
        """Lee un archivo exportado de chat y devuelve los turnos agrupados."""
        pass


class MemoriaRepositoryPort(ABC):
    @abstractmethod
    def guardar_bloques(self, id_eclon: str, bloques: list[BloqueMemoria]) -> None:
        """Persiste los bloques de memoria aislados por id_eclon."""
        pass

    @abstractmethod
    def buscar_relevantes(self, id_eclon: str, consulta: str, cantidad: int = 3) -> list[str]:
        """Recupera los fragmentos de conversación más parecidos a la consulta."""
        pass


class IAProviderPort(ABC):
    @abstractmethod
    def generar_respuesta(
        self,
        system_prompt: str,
        mensaje_usuario: str,
        historial_corto: list[Mensaje],
    ) -> str:
        """Envía el prompt, historial reciente y mensaje actual al modelo de IA."""
        pass