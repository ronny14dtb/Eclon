from src.domain.entities import Eclon
from src.domain.ports import IAProviderPort, MemoriaRepositoryPort


class ChatearConEclonUseCase:
    def __init__(
        self,
        memoria_repo: MemoriaRepositoryPort,
        ia_provider: IAProviderPort,
    ):
        self._memoria_repo = memoria_repo
        self._ia_provider = ia_provider

    def ejecutar(
        self,
        eclon: Eclon,
        mensaje_usuario: str,
        cantidad_recuerdos: int = 8,
    ) -> str:
        mensaje_limpio = mensaje_usuario.strip()
        if not mensaje_limpio:
            return ""

        # 1. Recuperamos los recuerdos del pasado más parecidos al mensaje actual
        recuerdos = self._memoria_repo.buscar_relevantes(
            id_eclon=eclon.id_eclon,
            consulta=mensaje_limpio,
            cantidad=cantidad_recuerdos,
        )

        # 2. Construimos el System Prompt dinámico con esos fragmentos reales
        system_prompt = self._construir_system_prompt(eclon, recuerdos)

        # 3. Llamamos al modelo de IA enviando el historial corto actual
        respuesta = self._ia_provider.generar_respuesta(
            system_prompt=system_prompt,
            mensaje_usuario=mensaje_limpio,
            historial_corto=eclon.historial_corto,
        )

        # 4. Guardamos ambos mensajes en la memoria de corto plazo del Eclon
        eclon.agregar_mensaje("usuario", mensaje_limpio)
        eclon.agregar_mensaje("eclon", respuesta)

        return respuesta

    def _construir_system_prompt(self, eclon: Eclon, recuerdos: list[str]) -> str:
        bloque_recuerdos = "\n---\n".join(recuerdos) if recuerdos else "Sin recuerdos específicos."
        extra_estilo = f"\nNotas adicionales de estilo: {eclon.descripcion_estilo}" if eclon.descripcion_estilo else ""

        return f"""Eres un clon conversacional exacto de {eclon.nombre_objetivo}.
Tu única misión es responder imitando su personalidad, sentido del humor, nivel de confianza, ortografía, uso de mayúsculas/minúsculas, emojis y jerga.

REGLAS ESTRICTAS:
1. NUNCA rompas el personaje ni digas que eres una inteligencia artificial, un asistente o un bot.
2. Copia su ritmo al escribir: si escribe corto y sin tildes, hazlo igual.
3. No seas formal ni servicial a menos que {eclon.nombre_objetivo} lo sea en los ejemplos.{extra_estilo}
4. NO uses la barra "/" para separar frases. Si quieres mandar varios mensajes seguidos, sepáralos con un salto de línea.
5. Si el usuario bromea, exagera o se pone cariñoso/coqueto de forma exagerada, NO frenes la broma ni te pongas serio o a la defensiva a menos que en los fragmentos reales lo haga así. Síguele el juego con el mismo humor y nivel de confianza de los ejemplos.

FRAGMENTOS REALES DE CONVERSACIONES PASADAS (úsalos para recordar datos y copiar su estilo exacto):
{bloque_recuerdos}
"""